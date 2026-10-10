"""
EvalNLP - synthetic domain-specific NLI dataset generator (v2, single file).

This file is SELF-CONTAINED:
    ALL ORIGINAL SEEDS (LEGACY_SEED_ITEMS, unchanged) + NEW HAND-AUTHORED CLAIMS.
No separate seed_items_v1.py is needed. Run it from the project root:

    python -m research.generate_dataset

Output (written to research/data/)
----------------------------------
train.json, test.json                       -> [{"premise","hypothesis","label"}]
train_with_meta.json, test_with_meta.json   -> same + domain, claim_id, cluster_id, pair_type
dataset_stats.json                          -> counts per label / domain / split

A runtime check verifies that every original (premise, hypothesis, label)
triple is present in the final output.

Authoring format for new claims
-------------------------------
Each CLUSTER is a group of 3-8 sibling claims from one domain. A claim is
    (claim_text, [equivalent paraphrases], [false-but-realistic statements])
Rules for authors:
  * paraphrases must be mutually EQUIVALENT to the claim (no extra detail,
    no weaker/stronger wording), because they are re-used as hypotheses;
  * false statements must be false GIVEN the claim (no "not X" shortcuts);
  * claims in one cluster must be independent of each other (no claim may
    imply or contradict a sibling). Siblings automatically supply the
    neutral hard negatives, so keep them topically close but logically
    independent.

From each claim the generator derives:
  entailment    : paraphrase -> claim              (primary)
                  paraphrase -> other paraphrase   (cross)
  contradiction : false statement -> claim         (primary)
                  paraphrase -> false statement    (cross; claim is true, so false stmt is false)
  neutral       : true sibling statement -> claim  (primary hard negative)
                  true sibling statement -> paraphrase (cross)
"""
import argparse
import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

SEED = 42  # reproducibility - cite this in the paper
TEST_FRACTION = 0.2

# Per-claim generation budget (new claims only)
N_PARA_PARA = 3          # entailment: paraphrase -> paraphrase
N_PARA_FALSE = 3         # contradiction: paraphrase -> false statement
N_NEUTRAL_PRIMARY = 4    # neutral: sibling statement -> claim
N_NEUTRAL_CROSS = 2      # neutral: sibling statement -> paraphrase
NEAR_DUP_JACCARD = 0.85

DOMAIN_PREFIX = {
    "DBMS": "DBMS", "DSA": "DSA", "Networking": "NET", "OOP": "OOP",
    "Operating Systems": "OS", "Security": "SEC", "Software Engineering": "SE",
}
IN_SCOPE = list(DOMAIN_PREFIX)
OUT_OF_SCOPE = "Out-of-scope (legacy)"

# ---------------------------------------------------------------------------
# ORIGINAL SEED ITEMS (unchanged from the first generator).
# Each entry: claim, entailing paraphrases, contradicting statements,
# neutral_hard (topically similar but unrelated) statements.
# ---------------------------------------------------------------------------
LEGACY_SEED_ITEMS = [
    {
        "claim": "A hash table resolves collisions between keys by using chaining or open addressing.",
        "entailing": [
            "Hash tables handle collisions using chaining or open addressing.",
            "When two keys collide in a hash table, chaining or open addressing is used to resolve it.",
            "Collision resolution in hash tables is done via chaining or open addressing techniques.",
        ],
        "contradicting": [
            "Hash tables never have collisions because every key gets a unique index.",
            "Hash tables do not need collision handling since collisions cannot occur.",
            "A hash table avoids collisions entirely by design, so no resolution strategy is needed.",
        ],
        "neutral_hard": [
            "Binary search trees store elements in sorted order for fast lookup.",
            "Arrays provide constant-time access using an index.",
            "A linked list stores elements as nodes connected by pointers.",
        ],
    },
    {
        "claim": "TCP guarantees reliable, ordered delivery of data between two hosts.",
        "entailing": [
            "TCP ensures that data arrives reliably and in the correct order.",
            "Reliable, ordered delivery between hosts is a core guarantee of TCP.",
            "TCP retransmits lost packets and reorders them to guarantee correct delivery.",
        ],
        "contradicting": [
            "TCP does not guarantee delivery order since it is a connectionless protocol.",
            "TCP never retransmits lost packets, so delivery is not reliable.",
            "TCP behaves exactly like UDP and provides no delivery guarantees.",
        ],
        "neutral_hard": [
            "UDP is a connectionless protocol used for fast, low-overhead transmission.",
            "IP addresses uniquely identify devices on a network.",
            "DNS translates domain names into IP addresses.",
        ],
    },
    {
        "claim": "A database transaction must satisfy ACID properties: atomicity, consistency, isolation, and durability.",
        "entailing": [
            "ACID stands for atomicity, consistency, isolation, and durability, which every transaction must satisfy.",
            "Transactions are required to be atomic, consistent, isolated, and durable.",
            "The ACID properties ensure transactions are reliable: atomic, consistent, isolated, durable.",
        ],
        "contradicting": [
            "Database transactions do not need to be atomic since partial updates are always acceptable.",
            "Isolation is not required for transactions because concurrent transactions never interfere.",
            "Durability is unnecessary because committed data can be lost after a crash without issue.",
        ],
        "neutral_hard": [
            "Indexing improves the speed of read queries in a database.",
            "Normalization reduces data redundancy in relational databases.",
            "A primary key uniquely identifies each row in a table.",
        ],
    },
    {
        "claim": "In an operating system, a deadlock occurs when processes wait indefinitely for resources held by each other.",
        "entailing": [
            "Deadlock happens when processes are stuck waiting on resources held by one another.",
            "A circular wait between processes holding each other's needed resources causes deadlock.",
            "Processes can deadlock if each is waiting for a resource the other is holding.",
        ],
        "contradicting": [
            "Deadlocks cannot occur in modern operating systems because resources are always available.",
            "Processes never wait on each other's resources, so deadlock is impossible by design.",
            "A deadlock resolves itself automatically without any intervention needed.",
        ],
        "neutral_hard": [
            "A process scheduler determines which process runs next on the CPU.",
            "Virtual memory allows programs to use more memory than physically available.",
            "A context switch saves and restores process state during multitasking.",
        ],
    },
    {
        "claim": "Recursion requires a base case to terminate and avoid infinite function calls.",
        "entailing": [
            "A recursive function needs a base case so it eventually stops calling itself.",
            "Without a base case, recursion would call itself indefinitely.",
            "The base case is what allows a recursive function to terminate correctly.",
        ],
        "contradicting": [
            "Recursive functions do not need a base case since they always terminate naturally.",
            "A recursive function can run forever without a base case and still work correctly.",
            "Base cases are optional in recursion and have no effect on termination.",
        ],
        "neutral_hard": [
            "Iteration uses loops instead of function calls to repeat a task.",
            "A stack overflow can occur when too many function calls are nested.",
            "Dynamic programming stores subproblem results to avoid recomputation.",
        ],
    },
    {
        "claim": "Polymorphism allows objects of different classes to be treated through a common interface.",
        "entailing": [
            "Polymorphism lets different classes be used interchangeably through a shared interface.",
            "Objects of different subclasses can respond to the same method call in their own way due to polymorphism.",
            "A common interface allows different object types to be treated uniformly through polymorphism.",
        ],
        "contradicting": [
            "Polymorphism requires every object to have exactly the same implementation of a method.",
            "Different classes cannot share a common interface, so polymorphism does not apply to them.",
            "Polymorphism means each object must be handled with completely separate, unrelated code paths.",
        ],
        "neutral_hard": [
            "Encapsulation hides internal implementation details behind a public interface.",
            "Inheritance allows a class to reuse fields and methods from a parent class.",
            "Abstraction focuses on essential features while hiding unnecessary implementation detail.",
        ],
    },
    {
        "claim": "Big-O notation describes the upper bound on an algorithm's growth rate as input size increases.",
        "entailing": [
            "Big-O gives an upper bound on how an algorithm's running time grows with input size.",
            "As input size increases, Big-O notation captures the worst-case growth rate of an algorithm.",
            "The upper bound on algorithmic complexity as input grows is expressed using Big-O notation.",
        ],
        "contradicting": [
            "Big-O notation measures the exact running time of an algorithm in seconds.",
            "Big-O describes the best-case performance of an algorithm, not its upper bound.",
            "An algorithm's growth rate has no relationship to its Big-O classification.",
        ],
        "neutral_hard": [
            "Big-Omega notation describes a lower bound on an algorithm's running time.",
            "Space complexity measures how much memory an algorithm uses.",
            "Amortized analysis averages the cost of operations over a sequence of operations.",
        ],
    },
    {
        "claim": "Cache memory stores frequently accessed data close to the CPU to reduce memory access latency.",
        "entailing": [
            "CPU caches keep frequently used data nearby to speed up access and cut latency.",
            "Cache memory reduces the time needed to access frequently used data by keeping it close to the CPU.",
            "Storing hot data near the CPU in cache memory lowers overall memory access time.",
        ],
        "contradicting": [
            "Cache memory is always slower to access than main memory, so it provides no speed benefit.",
            "The CPU never uses cache memory and always accesses main memory directly for every operation.",
            "Cache memory stores data randomly with no relation to how frequently it is accessed.",
        ],
        "neutral_hard": [
            "RAM provides temporary storage for data actively used by running programs.",
            "A hard disk drive stores data magnetically on spinning platters.",
            "Virtual memory extends usable memory by using disk space as an extension of RAM.",
        ],
    },
    {
        "claim": "Symmetric encryption uses the same key for both encryption and decryption of data.",
        "entailing": [
            "In symmetric encryption, one shared key is used to both encrypt and decrypt the data.",
            "Symmetric encryption relies on a single key that both parties use for encrypting and decrypting.",
            "The same secret key encrypts and decrypts data in a symmetric encryption scheme.",
        ],
        "contradicting": [
            "Symmetric encryption always uses two different keys, one for encryption and one for decryption.",
            "Symmetric encryption requires a public key and a private key like asymmetric encryption does.",
            "Decryption in symmetric encryption never uses the same key that was used for encryption.",
        ],
        "neutral_hard": [
            "Asymmetric encryption uses a public key and a private key pair.",
            "Hashing converts data into a fixed-size digest that cannot be reversed.",
            "Digital signatures verify the authenticity and integrity of a message.",
        ],
    },
    {
        "claim": "A compiler's lexical analysis phase converts source code into a stream of tokens.",
        "entailing": [
            "Lexical analysis breaks source code down into a sequence of tokens for further processing.",
            "The lexer scans source code and produces tokens as the first stage of compilation.",
            "Source code is transformed into tokens during the lexical analysis phase of compilation.",
        ],
        "contradicting": [
            "Lexical analysis directly produces executable machine code without any intermediate tokens.",
            "The lexer's job is to optimize code performance rather than generate tokens.",
            "Tokens are generated only after code generation, not during lexical analysis.",
        ],
        "neutral_hard": [
            "Syntax analysis builds a parse tree from a sequence of tokens.",
            "Semantic analysis checks for type errors and other meaning-related issues in code.",
            "Code generation produces the final machine code or bytecode output of a compiler.",
        ],
    },
    {
        "claim": "The CAP theorem states a distributed system can only guarantee two of consistency, availability, and partition tolerance at once.",
        "entailing": [
            "According to the CAP theorem, a distributed system can provide at most two of consistency, availability, and partition tolerance simultaneously.",
            "CAP theorem asserts that consistency, availability, and partition tolerance cannot all be fully guaranteed together in a distributed system.",
            "A distributed system must trade off between consistency, availability, and partition tolerance, achieving only two at once.",
        ],
        "contradicting": [
            "The CAP theorem guarantees that a distributed system can achieve consistency, availability, and partition tolerance all at the same time.",
            "Partition tolerance is unnecessary in distributed systems according to the CAP theorem.",
            "CAP theorem states that consistency and availability have no trade-off relationship in distributed systems.",
        ],
        "neutral_hard": [
            "Eventual consistency means replicas will converge to the same value given enough time.",
            "Sharding splits a database horizontally across multiple servers.",
            "A load balancer distributes incoming requests across multiple servers.",
        ],
    },
    {
        "claim": "Overfitting occurs when a machine learning model learns noise in training data and fails to generalize to new data.",
        "entailing": [
            "A model overfits when it captures noise in the training set instead of the underlying pattern, hurting generalization.",
            "Overfitting happens when a model performs well on training data but poorly on unseen data due to learning noise.",
            "When a model memorizes training data noise rather than general patterns, it overfits and generalizes poorly.",
        ],
        "contradicting": [
            "Overfitting means a model generalizes extremely well to new, unseen data.",
            "A model that overfits always performs better on the test set than on the training set.",
            "Overfitting has no relationship to how well a model performs on data it has not seen before.",
        ],
        "neutral_hard": [
            "Underfitting occurs when a model is too simple to capture the underlying pattern in data.",
            "Regularization techniques like L1 and L2 penalize large model weights to reduce complexity.",
            "Cross-validation splits data into multiple folds to evaluate model performance more reliably.",
        ],
    },
    {
        "claim": "Git tracks changes to files over time and allows multiple developers to collaborate through branching and merging.",
        "entailing": [
            "Git records file changes over time and supports collaboration via branches that can be merged.",
            "Multiple developers can work in parallel using Git branches and later merge their changes together.",
            "Version history and collaborative branching and merging are core capabilities of Git.",
        ],
        "contradicting": [
            "Git only allows a single developer to work on a project at a time with no branching support.",
            "Git does not track any history of file changes over time.",
            "Merging branches in Git is impossible once they have diverged from each other.",
        ],
        "neutral_hard": [
            "A pull request proposes changes from one branch to be reviewed before merging.",
            "A commit represents a snapshot of changes at a specific point in time.",
            "A merge conflict occurs when changes to the same lines of code cannot be automatically combined.",
        ],
    },
    {
        "claim": "Breadth-first search explores all neighbors of a node before moving to the next level, using a queue.",
        "entailing": [
            "BFS visits all neighboring nodes at the current depth before going deeper, using a queue data structure.",
            "A queue-based traversal that explores level by level, visiting neighbors first, describes BFS.",
            "BFS uses a queue to ensure nodes are explored level by level, neighbors before deeper nodes.",
        ],
        "contradicting": [
            "Breadth-first search always uses a stack instead of a queue to explore nodes.",
            "BFS explores as deep as possible along one path before backtracking, just like DFS.",
            "Breadth-first search visits nodes in a completely random order with no level-based structure.",
        ],
        "neutral_hard": [
            "Depth-first search explores as far as possible along a branch before backtracking, using a stack.",
            "Dijkstra's algorithm finds the shortest path in a weighted graph using a priority queue.",
            "A topological sort orders nodes in a directed acyclic graph based on dependencies.",
        ],
    },
    {
        "claim": "In a binary search tree, the left subtree of a node contains only values smaller than the node's value.",
        "entailing": [
            "A BST maintains the property that all values in a node's left subtree are smaller than that node's value.",
            "The left subtree of any node in a binary search tree holds only smaller values than the node itself.",
            "By definition, values less than a node are placed in its left subtree in a binary search tree.",
        ],
        "contradicting": [
            "In a binary search tree, the left subtree contains only values larger than the node's value.",
            "A BST places values randomly without any ordering constraint between a node and its subtrees.",
            "The left and right subtrees of a BST node can contain any values regardless of size.",
        ],
        "neutral_hard": [
            "A heap maintains a parent-child ordering property but not a left-right value ordering like a BST.",
            "An AVL tree is a self-balancing binary search tree that maintains height balance.",
            "A trie is a tree structure used for efficient prefix-based string lookups.",
        ],
    },
    {
        "claim": "A pure function always produces the same output for the same input and has no side effects.",
        "entailing": [
            "Pure functions return identical output for identical input and never modify external state.",
            "Given the same input, a pure function always yields the same result and causes no side effects.",
            "The defining property of a pure function is deterministic output with zero side effects.",
        ],
        "contradicting": [
            "A pure function can modify global variables and produce different outputs for the same input.",
            "Pure functions are defined by having side effects like writing to a file or database.",
            "The output of a pure function changes unpredictably even when given the same input repeatedly.",
        ],
        "neutral_hard": [
            "Higher-order functions take other functions as arguments or return them as results.",
            "Immutability means data cannot be changed once it has been created.",
            "Function composition combines multiple functions to build more complex behavior.",
        ],
    },
    {
        "claim": "Unit tests verify that individual components of code work correctly in isolation.",
        "entailing": [
            "Unit tests check that individual pieces of code behave correctly when tested on their own.",
            "Testing components in isolation to confirm correct behavior is the purpose of unit tests.",
            "A unit test validates a single function or component independently of the rest of the system.",
        ],
        "contradicting": [
            "Unit tests always require the entire system to be running together to verify correctness.",
            "Unit tests are designed to test how multiple systems interact with each other, not individual components.",
            "Individual components never need to be tested in isolation according to unit testing principles.",
        ],
        "neutral_hard": [
            "Integration tests verify that multiple components work correctly together.",
            "End-to-end tests validate an entire application flow from start to finish.",
            "Test coverage measures what percentage of code is executed by a test suite.",
        ],
    },
    {
        "claim": "A race condition occurs when multiple threads access shared data concurrently without proper synchronization.",
        "entailing": [
            "Race conditions happen when concurrent threads access shared data without adequate synchronization.",
            "Unsynchronized concurrent access to shared data by multiple threads causes race conditions.",
            "When threads read and write shared state simultaneously without locks, a race condition can occur.",
        ],
        "contradicting": [
            "Race conditions can never happen if multiple threads access shared data at the same time.",
            "Proper synchronization always causes race conditions rather than preventing them.",
            "A race condition requires only a single thread and no shared data at all.",
        ],
        "neutral_hard": [
            "A mutex is a locking mechanism used to ensure exclusive access to a shared resource.",
            "Deadlock occurs when threads wait indefinitely for resources held by each other.",
            "A semaphore controls access to a resource by multiple threads using a counter.",
        ],
    },
    {
        "claim": "Indexing a database column speeds up read queries at the cost of slower writes and extra storage.",
        "entailing": [
            "Adding an index makes reads faster but slows down writes and uses more storage space.",
            "Database indexes trade off write speed and storage for faster query performance on reads.",
            "Read queries become faster with an index, while write operations and storage usage increase.",
        ],
        "contradicting": [
            "Indexing a database column has no effect on read or write query performance.",
            "Adding an index always makes both reads and writes faster with no storage cost.",
            "Indexes slow down read queries while making write queries faster.",
        ],
        "neutral_hard": [
            "A foreign key enforces a relationship between two tables in a relational database.",
            "Normalization organizes data to reduce redundancy across tables.",
            "A view is a virtual table based on the result of a stored query.",
        ],
    },
    {
        "claim": "HTTP is a stateless protocol, meaning each request is processed independently without memory of previous requests.",
        "entailing": [
            "Each HTTP request is handled independently since HTTP itself does not retain memory of past requests.",
            "HTTP's stateless nature means the server does not remember previous requests from the same client by default.",
            "Because HTTP is stateless, every request must carry all the information needed since prior requests are not remembered.",
        ],
        "contradicting": [
            "HTTP is a stateful protocol that automatically remembers all previous requests from a client.",
            "Each HTTP request depends on and has full memory of every prior request by default.",
            "The stateless nature of HTTP means servers permanently store the context of every past request.",
        ],
        "neutral_hard": [
            "Cookies allow a server to maintain some state across multiple HTTP requests.",
            "A session token identifies a user across multiple requests to a web server.",
            "REST is an architectural style commonly built on top of the HTTP protocol.",
        ],
    },
    {
        "claim": "Dynamic programming solves problems by breaking them into overlapping subproblems and storing their results.",
        "entailing": [
            "DP breaks a problem into overlapping subproblems and caches their results to avoid recomputation.",
            "Storing solutions to overlapping subproblems so they are not recomputed is the core idea of dynamic programming.",
            "Dynamic programming avoids redundant work by memoizing results of subproblems that repeat.",
        ],
        "contradicting": [
            "Dynamic programming never reuses previously computed results and recomputes everything from scratch each time.",
            "DP only works on problems with no overlapping subproblems at all.",
            "Storing subproblem results has no benefit in dynamic programming and is unnecessary.",
        ],
        "neutral_hard": [
            "Greedy algorithms make the locally optimal choice at each step without reconsidering past decisions.",
            "Divide and conquer splits a problem into independent subproblems solved separately.",
            "Backtracking explores all possible solutions and abandons paths that fail constraints.",
        ],
    },
    {
        "claim": "A microservices architecture structures an application as a collection of independently deployable services.",
        "entailing": [
            "In microservices, an application is composed of separate services that can each be deployed independently.",
            "Independently deployable, loosely coupled services make up a microservices architecture.",
            "Microservices break an application into small services that can be built and deployed on their own.",
        ],
        "contradicting": [
            "A microservices architecture requires the entire application to be deployed as a single unit at once.",
            "Services in a microservices architecture cannot be deployed independently of one another.",
            "Microservices architecture means all functionality must live in one tightly coupled codebase.",
        ],
        "neutral_hard": [
            "A monolithic architecture bundles all application functionality into a single deployable unit.",
            "An API gateway routes client requests to the appropriate backend service.",
            "Containerization packages an application with its dependencies for consistent deployment.",
        ],
    },
    {
        "claim": "Normalization in relational databases reduces data redundancy by organizing data into related tables.",
        "entailing": [
            "Organizing data across related tables to minimize redundancy is what normalization achieves.",
            "Normalization splits data into related tables specifically to reduce duplicate information.",
            "Reducing redundant data by structuring it into related tables is the goal of database normalization.",
        ],
        "contradicting": [
            "Normalization increases data redundancy by duplicating information across as many tables as possible.",
            "Normalization has no effect on redundancy and only changes how tables are named.",
            "Organizing data into related tables during normalization is unrelated to reducing redundancy.",
        ],
        "neutral_hard": [
            "Denormalization intentionally introduces redundancy to improve read performance.",
            "A composite key uses multiple columns together to uniquely identify a row.",
            "A join combines rows from two or more tables based on a related column.",
        ],
    },
    {
        "claim": "In object-oriented programming, encapsulation restricts direct access to an object's internal state.",
        "entailing": [
            "Encapsulation hides an object's internal state and restricts direct access from outside code.",
            "Restricting direct access to internal data while exposing controlled methods is what encapsulation provides.",
            "An object's internal state is protected from outside access through encapsulation.",
        ],
        "contradicting": [
            "Encapsulation exposes all of an object's internal state directly with no restrictions.",
            "Object-oriented programming requires internal state to always be freely accessible from anywhere.",
            "Encapsulation means every field of an object must be public by default.",
        ],
        "neutral_hard": [
            "Inheritance allows a subclass to acquire properties and methods from a parent class.",
            "Method overriding lets a subclass provide a specific implementation of a method already defined in its parent.",
            "An interface defines a contract of methods that implementing classes must fulfill.",
        ],
    },
    {
        "claim": "Load balancing distributes incoming network traffic across multiple servers to prevent any single server from being overwhelmed.",
        "entailing": [
            "Distributing traffic across multiple servers so no single one is overloaded is the purpose of load balancing.",
            "Load balancers spread incoming requests across servers to avoid overwhelming any one of them.",
            "Preventing a single server from bearing all the traffic is achieved through load balancing across multiple servers.",
        ],
        "contradicting": [
            "Load balancing sends all incoming traffic to a single server regardless of its current load.",
            "Load balancers have no effect on how traffic is distributed among servers.",
            "Distributing traffic across servers has nothing to do with preventing server overload.",
        ],
        "neutral_hard": [
            "A content delivery network caches content closer to users to reduce latency.",
            "Horizontal scaling adds more servers to handle increased load.",
            "A reverse proxy forwards client requests to backend servers on their behalf.",
        ],
    },
    {
        "claim": "A stack follows Last-In-First-Out order, where the most recently added element is removed first.",
        "entailing": [
            "In a stack, the last element pushed is the first one popped, following LIFO order.",
            "Stacks remove the most recently added element before any earlier ones, which is LIFO behavior.",
            "The Last-In-First-Out principle governs how elements are added and removed from a stack.",
        ],
        "contradicting": [
            "A stack follows First-In-First-Out order, removing the oldest element first.",
            "In a stack, elements are removed in a completely random order unrelated to insertion order.",
            "The most recently added element in a stack is always removed last, not first.",
        ],
        "neutral_hard": [
            "A queue follows First-In-First-Out order, removing the oldest element first.",
            "A deque allows insertion and removal from both ends of the structure.",
            "A priority queue removes elements based on priority rather than insertion order.",
        ],
    },
    {
        "claim": "Public key infrastructure uses a pair of keys, where the public key encrypts data and the private key decrypts it.",
        "entailing": [
            "In PKI, data encrypted with the public key can only be decrypted using the corresponding private key.",
            "A public-private key pair is used in PKI, where the public key handles encryption and the private key handles decryption.",
            "PKI relies on encrypting with a public key and decrypting with a matching private key.",
        ],
        "contradicting": [
            "Public key infrastructure uses the same single key for both encryption and decryption.",
            "In PKI, the private key is used to encrypt data and the public key is used to decrypt it, reversing the actual roles.",
            "Public key infrastructure does not require any key pairing between public and private keys.",
        ],
        "neutral_hard": [
            "A digital certificate binds a public key to an identity, verified by a certificate authority.",
            "Symmetric encryption uses a single shared key for both encryption and decryption.",
            "A hash function produces a fixed-size output regardless of input size.",
        ],
    },
    {
        "claim": "A binary search algorithm requires the input array to be sorted before it can correctly find a target value.",
        "entailing": [
            "Binary search only works correctly on an array that has already been sorted.",
            "For binary search to function properly, the input array must be sorted first.",
            "Correct results from binary search depend on the array being sorted beforehand.",
        ],
        "contradicting": [
            "Binary search works correctly on completely unsorted arrays without any issue.",
            "Sorting the array has no effect on whether binary search produces correct results.",
            "Binary search does not require any particular ordering of the input array.",
        ],
        "neutral_hard": [
            "Linear search checks each element sequentially and works on unsorted arrays.",
            "Merge sort recursively divides an array and merges sorted halves back together.",
            "Quicksort selects a pivot element to partition the array during sorting.",
        ],
    },
    {
        "claim": "Garbage collection automatically reclaims memory that is no longer reachable by a running program.",
        "entailing": [
            "Memory that a program can no longer reach is automatically freed by garbage collection.",
            "Garbage collection identifies and reclaims unreachable memory without manual intervention.",
            "Unreachable memory is automatically cleaned up through the garbage collection process.",
        ],
        "contradicting": [
            "Garbage collection requires the programmer to manually free every unreachable object.",
            "Garbage collection never reclaims memory and leaves all allocated memory in place permanently.",
            "Memory reachability has no bearing on what garbage collection reclaims.",
        ],
        "neutral_hard": [
            "Manual memory management requires explicitly allocating and freeing memory in languages like C.",
            "A memory leak occurs when allocated memory is never released even though it is no longer needed.",
            "Reference counting tracks how many references point to an object to determine if it can be freed.",
        ],
    },
    {
        "claim": "REST APIs use standard HTTP methods like GET, POST, PUT, and DELETE to perform operations on resources.",
        "entailing": [
            "Standard HTTP methods such as GET, POST, PUT, and DELETE are used by REST APIs to operate on resources.",
            "REST APIs map operations on resources to HTTP methods like GET, POST, PUT, and DELETE.",
            "Performing create, read, update, and delete operations in a REST API relies on standard HTTP methods.",
        ],
        "contradicting": [
            "REST APIs never use standard HTTP methods and instead rely entirely on custom protocols.",
            "GET, POST, PUT, and DELETE have no defined role in how REST APIs operate on resources.",
            "REST APIs require a single HTTP method to perform every possible operation on a resource.",
        ],
        "neutral_hard": [
            "GraphQL allows clients to request exactly the data fields they need in a single query.",
            "JSON is a common data format used for exchanging data in web APIs.",
            "An API rate limit restricts how many requests a client can make in a given time period.",
        ],
    },
    {
        "claim": "UDP is a fast, connectionless protocol that provides no delivery guarantees.",
        "entailing": [
            "UDP is connectionless and offers no guarantees that data will be delivered.",
            "Being fast and lightweight, UDP does not guarantee reliable delivery of packets.",
            "UDP prioritizes speed over reliability and provides no delivery guarantees at all.",
            "Unlike connection-oriented protocols, UDP sends data without guaranteeing it arrives.",
        ],
        "contradicting": [
            "UDP guarantees reliable, ordered delivery of every packet, just like TCP does.",
            "UDP is a connection-oriented protocol that ensures no data is ever lost.",
            "Delivery guarantees are a core feature of UDP, ensuring packets always arrive in order.",
        ],
        "neutral_hard": [
            "TCP guarantees reliable, ordered delivery of data between two hosts.",
            "TCP establishes a connection using a three-way handshake before sending data.",
            "TCP uses acknowledgments and retransmission to ensure reliable delivery.",
        ],
    },
]

# ---------------------------------------------------------------------------
# Domain tagging for the ORIGINAL seeds (substring of claim, lower-cased).
# Three original seeds (compiler lexing, overfitting, pure functions) are
# outside the seven requested domains; they are KEPT and tagged separately.
# ---------------------------------------------------------------------------
LEGACY_DOMAIN_RULES = [
    ("hash table", "DSA"), ("tcp guarantees", "Networking"), ("acid properties", "DBMS"),
    ("deadlock", "Operating Systems"), ("recursion requires", "DSA"),
    ("polymorphism allows", "OOP"), ("big-o", "DSA"), ("cache memory", "Operating Systems"),
    ("symmetric encryption", "Security"), ("lexical analysis", OUT_OF_SCOPE),
    ("cap theorem", "DBMS"), ("overfitting", OUT_OF_SCOPE), ("git tracks", "Software Engineering"),
    ("breadth-first", "DSA"), ("binary search tree", "DSA"), ("pure function", OUT_OF_SCOPE),
    ("unit tests", "Software Engineering"), ("race condition", "Operating Systems"),
    ("indexing a database", "DBMS"), ("http is a stateless", "Networking"),
    ("dynamic programming", "DSA"), ("microservices", "Software Engineering"),
    ("normalization in relational", "DBMS"), ("encapsulation restricts", "OOP"),
    ("load balancing", "Networking"), ("stack follows", "DSA"),
    ("public key infrastructure", "Security"), ("binary search algorithm", "DSA"),
    ("garbage collection", "Operating Systems"), ("rest apis", "Networking"),
    ("udp is", "Networking"),
]


def legacy_domain(claim):
    c = claim.lower()
    for key, dom in LEGACY_DOMAIN_RULES:
        if key in c:
            return dom
    return OUT_OF_SCOPE


# ---------------------------------------------------------------------------
# NEW CLAIMS
# ---------------------------------------------------------------------------
CLUSTERS = []


def cluster(cid, domain, claims):
    CLUSTERS.append({"id": cid, "domain": domain, "claims": claims})


# ============================== DSA ========================================
cluster("DSA-LINEAR", "DSA", [
    ("A queue follows First-In-First-Out ordering, so the earliest inserted element is removed first.",
     ["Elements leave a queue in the same order in which they were enqueued.",
      "Queue operations obey a first-come, first-served discipline.",
      "The element that has waited longest in a queue is dequeued next."],
     ["A queue removes the most recently inserted element first.",
      "Dequeue in a queue always returns the newest element, which makes it LIFO.",
      "In a queue, the last element enqueued is the first one served."]),
    ("Pushing and popping the top of a stack are constant-time operations.",
     ["Adding or removing the top element of a stack takes O(1) time.",
      "Stack push and pop do not depend on how many elements are stored.",
      "Each stack push or pop costs constant time regardless of stack size."],
     ["Popping from a stack takes O(n) time because every element must be shifted.",
      "Push on a stack runs in O(log n) time since it must find the insertion point.",
      "Stack operations take linear time in the number of stored elements."]),
    ("Accessing the k-th element of a singly linked list takes O(k) time because nodes must be traversed from the head.",
     ["A singly linked list has no random access, so reaching index k means following k links from the head.",
      "Indexing into a singly linked list is linear in the index, unlike an array.",
      "To get the k-th node of a singly linked list you must walk the pointers from the head."],
     ["A singly linked list supports O(1) random access to any index like an array.",
      "Reaching the k-th element of a linked list takes O(log k) time using binary search over the nodes.",
      "Linked list elements are stored contiguously in memory, so indexing is a direct address computation."]),
    ("A min-heap guarantees that its smallest element is stored at the root.",
     ["In a min-heap the root always holds the minimum value.",
      "Peeking at the minimum of a min-heap just means reading the root node.",
      "A min-heap keeps its smallest element at the top of the tree."],
     ["A min-heap keeps its largest element at the root.",
      "In a min-heap the smallest element sits at a leaf and is found only by scanning the leaves.",
      "A min-heap places no constraint on the root, so the minimum can be at any node."]),
])

cluster("DSA-ALGO-COMPLEXITY", "DSA", [
    ("Merge sort runs in O(n log n) time in the best, average, and worst cases.",
     ["The time complexity of merge sort is O(n log n) regardless of how the input is arranged.",
      "Merge sort has no bad input: it always takes O(n log n) time.",
      "Whether the input is sorted, reversed, or random, merge sort needs O(n log n) time."],
     ["Merge sort degrades to O(n^2) time on already sorted input.",
      "Merge sort has an O(n^2) worst case when the array contains many duplicate elements.",
      "Merge sort's running time is O(n^2) in the worst case and O(n log n) only on average."]),
    ("Quicksort has an O(n^2) worst case, which occurs when pivots split the array very unevenly.",
     ["Quicksort is quadratic in the worst case, which happens when partitions are highly unbalanced.",
      "Highly uneven partitions push quicksort's running time to O(n^2).",
      "Quicksort does not guarantee O(n log n); badly unbalanced pivots can make it O(n^2)."],
     ["Quicksort is guaranteed O(n log n) in every case regardless of pivot choice.",
      "Quicksort's worst case is O(n) when the pivot is chosen poorly.",
      "Unbalanced partitions make quicksort run in O(log n) time."]),
    ("Binary search on a sorted array of n elements takes O(log n) time.",
     ["Each step of binary search halves the remaining range, so it needs logarithmic time.",
      "Searching a sorted array with binary search is logarithmic in n.",
      "The running time of binary search grows as log n with the array size."],
     ["Binary search takes O(n) time in the worst case because it may check every element.",
      "Binary search runs in O(1) time on a sorted array.",
      "Binary search takes O(n log n) time on a sorted array."]),
    ("A hash table offers O(1) average-case lookup but O(n) worst-case lookup.",
     ["Hash table lookups are constant time on average, though they can degrade to linear time in the worst case.",
      "On average a hash table lookup is O(1); with many collisions it can slow to O(n).",
      "The expected cost of a hash lookup is constant, but the worst case is linear."],
     ["Hash table lookup is O(log n) on average because keys are kept sorted.",
      "Hash table lookups are guaranteed O(1) even in the worst case.",
      "A hash table lookup is always O(n) on average."]),
    ("A balanced binary search tree such as an AVL tree guarantees O(log n) lookup, insertion, and deletion.",
     ["AVL trees stay height-balanced, so search, insert, and delete all take O(log n).",
      "Self-balancing BSTs keep their height logarithmic, giving O(log n) lookup, insertion, and deletion.",
      "Operations on a balanced BST like an AVL tree cost logarithmic time in the worst case."],
     ["An AVL tree can degrade to O(n) lookups when keys are inserted in sorted order.",
      "Insertion into an AVL tree takes O(n) time because the whole tree must be rebalanced.",
      "AVL trees give O(1) lookup because they are balanced."]),
])

cluster("DSA-GRAPH-PARADIGM", "DSA", [
    ("Dijkstra's algorithm requires non-negative edge weights for its shortest-path results to be correct.",
     ["With negative edges, Dijkstra's algorithm can no longer guarantee correct shortest paths.",
      "Correctness of Dijkstra's algorithm depends on all edge weights being non-negative.",
      "Dijkstra's algorithm is only valid on graphs without negative-weight edges."],
     ["Dijkstra's algorithm handles negative edge weights correctly as long as the graph has no cycles.",
      "Dijkstra's algorithm works correctly with negative edge weights and is preferred over Bellman-Ford for that reason.",
      "Negative edge weights make no difference to the correctness of Dijkstra's algorithm."]),
    ("The Bellman-Ford algorithm can handle negative edge weights and can detect negative-weight cycles.",
     ["Bellman-Ford supports graphs with negative edges and is able to report negative cycles.",
      "Graphs containing negative-weight edges are fine for Bellman-Ford, and it can also flag negative cycles.",
      "Bellman-Ford can relax negative edges correctly and can tell when a negative cycle exists."],
     ["Bellman-Ford cannot be used on graphs with negative edge weights.",
      "Bellman-Ford is unable to detect negative-weight cycles.",
      "Bellman-Ford only works on unweighted graphs."]),
    ("Depth-first search can be implemented either recursively or with an explicit stack.",
     ["DFS may use the call stack through recursion or an explicit stack data structure.",
      "You can write depth-first search recursively, or iteratively by managing your own stack.",
      "Either recursion or a manual stack can drive a depth-first traversal."],
     ["Depth-first search can only be implemented with a queue.",
      "DFS is impossible to implement iteratively because it fundamentally depends on recursion.",
      "An explicit stack cannot be used for DFS; only recursion can."]),
    ("Greedy algorithms make the locally optimal choice at each step and do not always yield a globally optimal solution.",
     ["Choosing the locally best option at every step is the greedy approach, which is not always globally optimal.",
      "Greedy algorithms commit to locally optimal choices, and for some problems the result is not the global optimum.",
      "Greedy methods can be suboptimal because local choices do not always add up to a global optimum."],
     ["Greedy algorithms are guaranteed to find the globally optimal solution for every optimization problem.",
      "A greedy algorithm revisits and revises earlier choices to guarantee optimality.",
      "Greedy algorithms consider every possible combination of choices before committing."]),
])

# ============================== NETWORKING =================================
cluster("NET-TRANSPORT-NETWORK", "Networking", [
    ("TCP establishes a connection using a three-way handshake before data is exchanged.",
     ["Before any application data flows, TCP performs a SYN, SYN-ACK, ACK handshake.",
      "A TCP connection begins with a three-step handshake between client and server.",
      "TCP sets up a connection by exchanging three segments before transmitting data."],
     ["TCP starts sending data immediately without any connection setup.",
      "TCP uses a two-way handshake consisting of only a request and a response.",
      "A TCP connection is established through a four-way handshake."]),
    ("TCP flow control uses a receive window so that a sender does not overwhelm a slow receiver.",
     ["The advertised window in TCP tells the sender how much data the receiver can accept.",
      "TCP prevents a fast sender from flooding a slow receiver using window-based flow control.",
      "With TCP flow control, the receiver's window size limits how much data the sender may have outstanding."],
     ["TCP flow control is implemented by routers dropping packets when they are congested.",
      "TCP flow control lets the sender transmit at any rate regardless of the receiver's buffer.",
      "In TCP the sender, not the receiver, advertises the window that limits the data rate."]),
    ("The UDP header is only 8 bytes, much smaller than the minimum 20-byte TCP header.",
     ["UDP has a fixed 8-byte header, whereas a TCP header is at least 20 bytes.",
      "Per-packet header overhead is lower in UDP: 8 bytes versus TCP's 20-byte minimum.",
      "A minimal TCP header is 20 bytes, and UDP's header is just 8."],
     ["The UDP header is larger than the TCP header because UDP carries extra reliability fields.",
      "UDP and TCP headers are the same size.",
      "The minimum TCP header is 8 bytes while UDP's header is 20 bytes."]),
    ("IP provides best-effort packet delivery and does not guarantee delivery or ordering.",
     ["The Internet Protocol is best-effort: packets may be lost, duplicated, or reordered.",
      "IP by itself offers no guarantee that packets arrive, or that they arrive in order.",
      "Reliability is not provided at the IP layer; delivery is best-effort."],
     ["IP guarantees reliable in-order delivery of every packet.",
      "The IP layer retransmits lost packets automatically.",
      "IP ensures packets are delivered exactly once and in sequence."]),
    ("A MAC address identifies a network interface at the data link layer, while an IP address identifies a host at the network layer.",
     ["IP addresses work at the network layer, whereas MAC addresses belong to the data link layer.",
      "A MAC address is tied to a network interface at layer 2; an IP address is a layer 3 address.",
      "Layer 2 uses interface MAC addresses, and layer 3 uses IP addresses."],
     ["A MAC address operates at the network layer and an IP address at the data link layer.",
      "IP addresses are burned into the network card at manufacture and operate at layer 2.",
      "MAC addresses are used for routing packets across the internet between different networks."]),
])

cluster("NET-ADDRESSING", "Networking", [
    ("DNS translates human-readable domain names into IP addresses.",
     ["DNS resolves domain names to IP addresses.",
      "When you type a hostname, DNS is the system that looks up the IP address for it.",
      "The Domain Name System maps names like example.com to numeric addresses."],
     ["DNS assigns IP addresses to devices when they join a network.",
      "DNS translates IP addresses into MAC addresses.",
      "DNS translates domain names into MAC addresses used on the local link."]),
    ("DHCP automatically assigns IP configuration, such as an IP address and default gateway, to hosts on a network.",
     ["Clients can get their IP address and default gateway automatically from a DHCP server.",
      "DHCP removes the need for manual IP setup by providing addresses and configuration like the default gateway.",
      "A DHCP server dynamically provides hosts with an IP address and related settings such as the gateway."],
     ["DHCP translates domain names into IP addresses.",
      "With DHCP, every host must be configured with a static IP address by hand.",
      "DHCP maps IP addresses to MAC addresses so frames can be delivered on the local link."]),
    ("ARP resolves an IP address to a MAC address on a local network.",
     ["On a local network, ARP is used to find the MAC address that corresponds to a given IP address.",
      "ARP lets a host learn the hardware address belonging to an IP address on its LAN.",
      "Mapping an IP address to a MAC address on the local link is the job of ARP."],
     ["ARP resolves domain names to IP addresses.",
      "ARP maps MAC addresses to domain names across the internet.",
      "ARP determines the IP address for a known MAC address, not the other way around."]),
    ("A subnet mask separates the network portion of an IP address from the host portion.",
     ["The subnet mask tells you which bits of an IP address identify the network and which identify the host.",
      "Using the subnet mask, an address is split into network bits and host bits.",
      "A subnet mask marks where the network part of an IP address ends and the host part begins."],
     ["A subnet mask is used to translate private IP addresses into public ones.",
      "A subnet mask splits an IP address into a public half and a private half.",
      "A subnet mask converts an IP address into the MAC address of the host."]),
    ("NAT lets multiple devices on a private network share a single public IP address.",
     ["With NAT, many internal hosts can reach the internet through one public IP.",
      "Network address translation allows several private-network devices to use a shared public address.",
      "NAT maps private addresses onto a shared public address so many devices can share it."],
     ["NAT gives every private device its own unique public IP address.",
      "NAT is a protocol for translating domain names into IP addresses.",
      "NAT requires each device on the private network to have a separate public IP address."]),
    ("Routers forward packets between different networks based on IP addresses, whereas switches forward frames within a network based on MAC addresses.",
     ["Routers use IP addresses to move packets between networks, and switches use MAC addresses to move frames inside a network.",
      "Layer 3 routers route by destination IP; layer 2 switches forward by destination MAC.",
      "A switch looks at MAC addresses to forward frames locally, while a router uses IP addresses to connect separate networks."],
     ["Routers forward frames using MAC addresses, and switches connect separate networks using IP addresses.",
      "Switches are the devices that connect different networks using IP addresses, while routers only forward by MAC.",
      "Routers and switches both make forwarding decisions using only the MAC address."]),
])

cluster("NET-HTTP-WEB", "Networking", [
    ("HTTPS is HTTP carried over TLS, which encrypts the traffic and authenticates the server.",
     ["HTTPS runs HTTP on top of TLS to provide encryption and server authentication.",
      "With HTTPS, HTTP traffic is protected by TLS, so it is encrypted and the server's identity is verified.",
      "TLS underneath HTTPS gives confidentiality and server authentication."],
     ["HTTPS is a completely different protocol from HTTP that does not use TLS or SSL.",
      "HTTPS only compresses traffic and provides no encryption.",
      "HTTPS authenticates the client to the server but does not authenticate the server."]),
    ("HTTP status code 404 means the server could not find the requested resource.",
     ["A 404 response indicates the server cannot find what was asked for.",
      "404 Not Found is returned when the requested resource cannot be located.",
      "When a server answers with 404, the resource that was requested could not be found."],
     ["A 404 status means the request succeeded and the resource was returned.",
      "HTTP 404 indicates an internal server error.",
      "Status code 404 means the client is not authorized to access the resource."]),
    ("In HTTP, PUT is idempotent while POST is generally not.",
     ["Repeating the same PUT request has the same effect as sending it once, but repeating a POST may create additional resources.",
      "PUT is idempotent; POST is not guaranteed to be.",
      "Sending an identical PUT multiple times leaves the same resulting state, which does not hold for POST in general."],
     ["POST is idempotent while PUT is not.",
      "Both PUT and POST are always idempotent.",
      "Neither PUT nor POST can ever be idempotent."]),
    ("HTTP/2 multiplexes multiple requests and responses over a single TCP connection.",
     ["In HTTP/2, several requests and responses can be in flight at once on one TCP connection.",
      "HTTP/2 uses multiplexing so a single connection carries many concurrent streams.",
      "Multiple HTTP/2 streams share one TCP connection."],
     ["HTTP/2 requires a separate TCP connection for every request.",
      "HTTP/2 runs over UDP instead of TCP.",
      "HTTP/2 removed multiplexing in favor of strictly sequential request handling."]),
])

# ============================== DBMS =======================================
cluster("DBMS-KEYS-INDEXES", "DBMS", [
    ("A primary key uniquely identifies each row in a table and cannot contain NULL values.",
     ["Every row in a table is identified by its primary key, which must be unique and non-null.",
      "Primary key values must be unique across rows, and NULL is not allowed in them.",
      "A primary key column cannot hold NULLs and no two rows can share the same value."],
     ["A primary key may contain duplicate values as long as the rows differ elsewhere.",
      "Primary key columns are allowed to hold NULL.",
      "A primary key is only an optional label and does not enforce uniqueness."]),
    ("A foreign key references a key in another table to enforce referential integrity.",
     ["Foreign keys link a column to a key in another table so referential integrity is maintained.",
      "Referential integrity between two tables is enforced through a foreign key that points to a key in the other table.",
      "A foreign key points at a key in a different table to keep references consistent."],
     ["A foreign key uniquely identifies rows within its own table and does not refer to any other table.",
      "Foreign keys have no role in enforcing relationships between tables.",
      "A foreign key must always reference a non-key column of another table."]),
    ("A table can have only one primary key but can have multiple unique constraints.",
     ["Only one primary key is allowed per table, whereas several unique constraints may exist.",
      "A table is limited to a single primary key, while it may define multiple UNIQUE constraints.",
      "You can add many unique constraints to a table, but only one primary key."],
     ["A table can define several primary keys but only one unique constraint.",
      "Tables may have any number of primary keys.",
      "Only one unique constraint is allowed per table, but many primary keys are."]),
    ("A clustered index determines the physical ordering of rows in a table, so a table can have only one.",
     ["Because a clustered index dictates how table rows are stored, there can be just one per table.",
      "Data rows are stored in the order of the clustered index key, which limits a table to one clustered index.",
      "A table can only have one clustered index since rows can be physically sorted in only one way."],
     ["A table can have many clustered indexes at once.",
      "Clustered indexes are stored separately from the data and only hold pointers to the rows.",
      "A clustered index leaves the physical row order untouched and is a separate lookup structure."]),
    ("A non-clustered index is a separate structure that stores key values together with pointers to the table rows.",
     ["Non-clustered indexes keep indexed keys in a separate structure along with references to the actual rows.",
      "A non-clustered index does not reorder the table; it holds keys plus pointers to the data.",
      "The data rows are not rearranged by a non-clustered index, which is a separate lookup structure pointing to them."],
     ["A non-clustered index physically reorders the table rows to match the index key.",
      "A non-clustered index contains the table rows themselves in sorted order.",
      "Non-clustered indexes store no pointers and cannot locate rows."]),
])

cluster("DBMS-SQL-STATEMENTS", "DBMS", [
    ("DROP TABLE removes the table definition along with its data, while DELETE only removes rows and leaves the table in place.",
     ["DELETE removes rows but keeps the table, whereas DROP TABLE eliminates the table itself and its data.",
      "After a DELETE the table still exists; after DROP TABLE it is gone entirely, data and structure.",
      "DROP discards both the structure and the rows of a table, but DELETE affects only rows."],
     ["DROP TABLE removes only the rows and keeps the table structure intact.",
      "DELETE removes the table definition from the database.",
      "DELETE and DROP are identical in effect."]),
    ("TRUNCATE removes all rows from a table at once while keeping the table structure.",
     ["TRUNCATE empties a table of all its rows while preserving the table definition.",
      "Using TRUNCATE clears every row but the table itself remains.",
      "TRUNCATE wipes all rows from a table at once and the table definition stays."],
     ["TRUNCATE TABLE removes the table definition as well as the rows.",
      "TRUNCATE accepts a WHERE clause so you can remove only selected rows.",
      "TRUNCATE removes the table itself, so the table must be re-created afterwards."]),
    ("WHERE filters rows before grouping, while HAVING filters groups after aggregation.",
     ["HAVING is applied to aggregated groups, whereas WHERE is applied to individual rows before they are grouped.",
      "Row-level filtering happens in WHERE, and filtering on aggregate results happens in HAVING.",
      "You use WHERE to restrict rows prior to GROUP BY and HAVING to restrict the groups it produces."],
     ["WHERE filters groups after aggregation, and HAVING filters individual rows before grouping.",
      "HAVING is evaluated before GROUP BY on raw rows.",
      "WHERE can directly filter on aggregate functions such as SUM, which is why HAVING is unnecessary."]),
    ("An INNER JOIN returns only rows that have matching values in both tables.",
     ["INNER JOIN keeps only the rows for which the join condition matches in both tables.",
      "Rows without a match in the other table are excluded by an inner join.",
      "The result of an inner join is limited to row combinations that satisfy the join condition on both sides."],
     ["An INNER JOIN returns all rows from both tables, filling unmatched rows with NULL.",
      "An inner join keeps all rows from the left table even if they have no match.",
      "INNER JOIN always returns the full Cartesian product of the two tables."]),
    ("A LEFT OUTER JOIN returns all rows from the left table and matching rows from the right table, with NULLs where there is no match.",
     ["In a left outer join every left-table row appears in the result, and right-side columns are NULL when no match exists.",
      "LEFT JOIN preserves all rows of the left table, pairing them with matching right rows or NULLs.",
      "Unmatched left-table rows are kept by a LEFT OUTER JOIN, with NULLs in the right table's columns."],
     ["A LEFT OUTER JOIN drops left-table rows that lack a match on the right.",
      "LEFT JOIN returns all rows from the right table and only matching rows from the left.",
      "A left outer join returns only the rows that match in both tables."]),
])

cluster("DBMS-CONCEPTS", "DBMS", [
    ("A regular, non-materialized view stores a query definition rather than a separate copy of the data.",
     ["An ordinary view holds only the SQL query, and the data is read from the underlying tables when queried.",
      "Querying a standard view runs its stored definition against the base tables instead of reading a separate copy.",
      "Regular views do not keep their own copy of the data."],
     ["A regular view stores a physical copy of the result set that must be refreshed manually.",
      "Views contain their own independent data separate from the base tables.",
      "A non-materialized view is a physical index on the base table."]),
    ("A materialized view stores its query result physically, so its data can become stale relative to the base tables.",
     ["Because materialized views persist their results, they may lag behind changes in the underlying tables.",
      "The result set of a materialized view is stored physically and may not reflect recent base-table updates.",
      "A materialized view keeps a stored copy of its query result which can fall out of date."],
     ["A materialized view stores no data and re-executes its query on every read.",
      "A materialized view can never be out of date with respect to the base tables since it is just an alias.",
      "Materialized views are identical to regular views in storing only the query text."]),
    ("ACID databases emphasize strong consistency, whereas BASE systems favor availability and eventual consistency.",
     ["ACID emphasizes strict consistency; BASE trades that for availability and eventual consistency.",
      "BASE systems accept eventual consistency to remain available, while ACID databases prioritize strong consistency.",
      "Eventual consistency and high availability characterize BASE, whereas ACID focuses on strong consistency."],
     ["BASE guarantees immediate strong consistency while ACID only offers eventual consistency.",
      "ACID and BASE make exactly the same consistency guarantees.",
      "BASE systems offer stronger consistency guarantees than ACID transactions."]),
    ("A database transaction groups multiple operations so they are committed together or rolled back together.",
     ["Operations in a transaction succeed together or are undone together.",
      "Grouping several statements into a transaction means they either all take effect on commit or none do.",
      "A transaction treats a set of operations as one unit that can be committed or rolled back as a whole."],
     ["Each statement in a transaction commits independently and cannot be rolled back with the others.",
      "A transaction applies only the first operation and ignores the rest unless they are committed separately.",
      "Rolling back a transaction undoes only its last statement."]),
    ("Third normal form requires that non-key attributes depend only on the key and not on other non-key attributes.",
     ["In 3NF there are no transitive dependencies of non-key attributes on the primary key.",
      "A relation in third normal form has non-key attributes that depend directly on the key, not through another non-key attribute.",
      "3NF eliminates transitive dependencies among non-key attributes."],
     ["Third normal form requires that non-key attributes depend on other non-key attributes.",
      "3NF allows transitive dependencies as long as there are no partial dependencies.",
      "Third normal form requires every table to store all attributes in a single wide table."]),
])

# ============================== OPERATING SYSTEMS ==========================
cluster("OS-PROCESS-THREAD", "Operating Systems", [
    ("Threads of the same process share the process's address space, whereas separate processes have separate address spaces.",
     ["Within a process, threads share memory; different processes each have their own address space.",
      "Threads in one process see the same heap and code, while processes are isolated from each other in memory.",
      "Processes get isolated address spaces, but the threads inside a process share one."],
     ["Each thread has its own private address space, while processes share a single address space.",
      "Separate processes share the same address space by default, unlike threads.",
      "Threads of a process are isolated from one another in memory the way processes are."]),
    ("Creating a thread is generally cheaper than creating a process.",
     ["Thread creation costs less than process creation.",
      "Spawning a new thread takes fewer resources than spawning a new process.",
      "Processes are heavier to create than threads."],
     ["Creating a thread is generally more expensive than creating a process.",
      "Threads need a full copy of the parent's address space, making them costlier to create than processes.",
      "Thread creation and process creation have identical cost."]),
    ("Switching between threads of the same process is cheaper than switching between processes.",
     ["A thread-to-thread switch inside a process is lighter than a full process context switch.",
      "Context switching between processes costs more than between threads of one process.",
      "Thread switches within a process are less expensive than process switches."],
     ["Switching between threads of the same process is more costly than switching between processes.",
      "Context switches between processes are free because no state needs to be saved.",
      "Thread context switches always cost exactly the same as process context switches."]),
    ("Deadlock requires four conditions to hold simultaneously: mutual exclusion, hold and wait, no preemption, and circular wait.",
     ["The Coffman conditions for deadlock are mutual exclusion, hold and wait, no preemption, and circular wait.",
      "All of mutual exclusion, hold and wait, no preemption, and circular wait must hold together for deadlock to occur.",
      "Deadlock can occur only when mutual exclusion, hold-and-wait, no preemption, and circular wait are all present."],
     ["Deadlock only needs mutual exclusion; the other conditions are optional.",
      "Breaking the circular wait condition does not prevent deadlock.",
      "Preemption of resources is one of the four conditions required for deadlock."]),
    ("Starvation occurs when a process is indefinitely denied the CPU time or resources it needs, even though the system as a whole keeps making progress.",
     ["A starved process waits indefinitely for CPU or resources while other processes continue to run.",
      "Starvation means some process never gets its turn even though others proceed.",
      "In starvation, one process is perpetually passed over while the system is not stuck as a whole."],
     ["Starvation is the state in which all processes wait on each other and none can proceed.",
      "Starvation happens only when two processes hold each other's resources.",
      "Starvation always implies that the entire system has stopped making progress."]),
    ("Aging gradually increases the priority of processes that have been waiting a long time, to prevent starvation.",
     ["Raising the priority of a process the longer it waits is called aging, and it is used to prevent starvation.",
      "Scheduler aging boosts the priority of long-waiting processes so they eventually run.",
      "To avoid starvation, a scheduler can use aging, increasing waiting processes' priority over time."],
     ["Aging lowers the priority of processes the longer they wait.",
      "Aging is a technique that causes starvation by favoring long-running processes.",
      "Aging is used to detect deadlocks by timing out waiting processes."]),
])

cluster("OS-SYNC-SCHED", "Operating Systems", [
    ("A mutex enforces mutual exclusion over a critical section so only one thread executes it at a time.",
     ["Only one thread can be inside the critical section guarded by a mutex at any moment.",
      "A mutex makes sure only one thread can enter the critical section at a time.",
      "Mutual exclusion on a shared critical section is what a mutex provides."],
     ["A mutex allows any number of threads into the critical section at once.",
      "A mutex lets exactly two threads share a critical section simultaneously.",
      "A mutex does not provide mutual exclusion and is used only to count available resources."]),
    ("A counting semaphore maintains a count that allows up to N threads to access a resource concurrently.",
     ["Semaphores keep a counter so that at most N threads can use a resource at once.",
      "A counting semaphore initialized to N lets N threads hold the resource simultaneously.",
      "With a counting semaphore, up to N concurrent accessors are allowed."],
     ["A counting semaphore permits only one thread at a time, exactly like a mutex.",
      "A counting semaphore allows an unlimited number of threads regardless of its count.",
      "The counter in a semaphore has no effect on how many threads may proceed."]),
    ("Round-robin scheduling gives each process a fixed time quantum in turn.",
     ["In round robin, processes take turns on the CPU, each running for at most one time slice.",
      "Round-robin cycles through ready processes, giving each one a time quantum.",
      "Each process gets the CPU for a fixed time slice in rotation under round-robin."],
     ["Round-robin always runs a process to completion before starting the next.",
      "Round-robin schedules the process with the shortest remaining time first.",
      "In round robin, the highest-priority process monopolizes the CPU until it finishes."]),
    ("Shortest Job First scheduling can starve long processes if short jobs keep arriving.",
     ["Under SJF, a long job may wait forever when shorter jobs continually arrive.",
      "Because SJF always prefers the shortest job, long jobs risk starvation.",
      "A steady stream of short jobs can indefinitely postpone a long process in SJF."],
     ["SJF can never starve any process because every job eventually becomes the shortest.",
      "SJF favors the longest job first, so short jobs starve.",
      "Shortest Job First guarantees that every process gets served in arrival order."]),
    ("Kernel mode allows unrestricted access to hardware and privileged instructions, whereas user mode is restricted.",
     ["Code in kernel mode can execute privileged instructions and access hardware directly; user-mode code cannot.",
      "User mode limits what a program can do, while kernel mode gives full access to hardware and privileged instructions.",
      "Privileged instructions are available in kernel mode but not to ordinary user-mode code."],
     ["User-mode programs can execute privileged instructions directly.",
      "Kernel mode is the restricted mode that application code runs in.",
      "Both modes have identical privileges; the distinction is only a naming convention."]),
])

cluster("OS-MEMORY", "Operating Systems", [
    ("Paging divides physical memory into fixed-size frames and the logical address space into pages of the same size.",
     ["A paging system maps fixed-size pages of the address space onto equally sized frames of physical memory.",
      "Fixed-size pages and equal-sized frames are the basic units in paging.",
      "Paging splits memory into equal-sized frames and the logical address space into equal-sized pages."],
     ["Paging splits memory into variable-sized logical units such as code, data, and stack.",
      "In paging, pages and frames can have different sizes chosen per process.",
      "Paging eliminates the need for physical memory to be divided into frames."]),
    ("Segmentation divides a program into variable-sized logical units such as code, data, and stack segments.",
     ["In segmentation, memory is organized into logical segments of varying length, like code, stack, and data.",
      "Segments reflect the program's logical structure and can have different sizes.",
      "A segmented address space has logical parts of unequal size such as code, heap, and stack."],
     ["Segmentation splits memory into fixed-size blocks without regard to program structure.",
      "All segments in segmentation must be exactly the same size.",
      "Segmentation divides memory into equal-sized pages."]),
    ("Virtual memory allows a process to use an address space larger than the available physical memory by using disk as backing store.",
     ["With virtual memory, a program can address more memory than the machine physically has, with disk providing the extra.",
      "Virtual memory lets processes run with address spaces bigger than RAM by paging to disk.",
      "Disk-backed virtual memory lets the logical address space exceed physical RAM."],
     ["A process can never use more memory than the physical RAM installed, even with virtual memory.",
      "Virtual memory is another name for physical RAM.",
      "Virtual memory requires the entire program to be loaded into physical memory before it runs."]),
    ("A page fault occurs when a process references a page that is not currently in physical memory.",
     ["Accessing a page that is not resident in RAM raises a page fault.",
      "When the page a process needs is not loaded in physical memory, a page fault occurs.",
      "A reference to a non-resident page is a page fault."],
     ["A page fault occurs whenever the CPU accesses a page that is already in physical memory.",
      "A page fault is the error raised when a process writes to the disk too quickly.",
      "Page faults only happen when the system runs out of disk space."]),
])

# ============================== OOP ========================================
cluster("OOP-PILLARS", "OOP", [
    ("Inheritance lets a subclass reuse and extend the fields and methods of its superclass.",
     ["A derived class acquires the members of its base class and can add its own.",
      "Through inheritance, a child class gets the behavior of its parent and may extend it.",
      "Subclasses can reuse and build on their parent class's fields and methods."],
     ["Inheritance prevents a subclass from using any members of its superclass.",
      "With inheritance, the parent class automatically gets all the methods defined in its subclasses.",
      "A subclass in inheritance cannot add new members beyond what the parent defines."]),
    ("Abstraction exposes essential behavior while hiding unnecessary implementation details.",
     ["Abstraction shows what an object does and hides how it does it.",
      "By abstracting, users see only the essential interface rather than internal implementation complexity.",
      "Hiding complexity behind a simplified interface is the point of abstraction."],
     ["Abstraction means exposing every implementation detail to the caller.",
      "Abstraction is about making all fields public so details are visible.",
      "Abstraction requires clients to understand an object's internal implementation before using it."]),
    ("Method overloading means defining multiple methods with the same name but different parameter lists in the same scope.",
     ["Overloading allows several methods in a class to share a name as long as their parameters differ.",
      "Same-named methods distinguished by their parameter lists are overloaded methods.",
      "In overloading, one name has several signatures: the parameter types or counts differ."],
     ["Overloading means a subclass replaces a parent's method with the same signature.",
      "Overloaded methods must have identical parameter lists and differ only in return type.",
      "Overloading requires an inheritance relationship between classes."]),
    ("Method overriding lets a subclass provide its own implementation of a method with the same signature as one in its superclass.",
     ["A subclass overrides a method by redefining it with the same signature as the parent's.",
      "Overriding replaces the inherited implementation of a method in the child class while keeping its signature.",
      "When a subclass redefines a parent's method with the same name and parameters, that is overriding."],
     ["Overriding means defining several methods with the same name but different parameters in one class.",
      "Overriding requires the subclass method to have a different parameter list from the parent method.",
      "A subclass cannot change the implementation of an inherited method."]),
    ("Runtime polymorphism is achieved through method overriding and dynamic dispatch.",
     ["Overridden methods called through a base reference are resolved at runtime by dynamic dispatch.",
      "Dynamic dispatch over overridden methods gives runtime polymorphism.",
      "With overriding, the method invoked is chosen at run time from the actual object type, which is runtime polymorphism."],
     ["Runtime polymorphism is achieved through method overloading resolved at compile time.",
      "Method overriding is resolved at compile time, so it cannot give runtime polymorphism.",
      "Runtime polymorphism requires that classes have no inheritance relationship."]),
])

cluster("OOP-CLASS-DESIGN", "OOP", [
    ("An abstract class can hold instance fields and implemented methods, while an interface cannot hold instance state.",
     ["Unlike an interface, an abstract class may contain instance fields along with concrete methods.",
      "Interfaces cannot carry per-instance state, but abstract classes can have fields and implemented behavior.",
      "Abstract classes may define instance variables and method bodies; interfaces may not have instance variables."],
     ["An interface can declare instance fields while an abstract class cannot.",
      "Abstract classes can never contain implemented methods.",
      "Interfaces and abstract classes are identical in what they can contain."]),
    ("An abstract class cannot be instantiated directly.",
     ["You cannot create an object of an abstract class with new.",
      "Direct instantiation of an abstract class is not allowed.",
      "Objects cannot be created directly from an abstract class; a concrete subclass is needed."],
     ["An abstract class can be instantiated directly with new.",
      "Abstract classes must be instantiated before their subclasses can be used.",
      "Instantiating an abstract class directly is the only way to use it."]),
    ("Composition models a has-a relationship, whereas inheritance models an is-a relationship.",
     ["Inheritance expresses 'is-a' and composition expresses 'has-a'.",
      "A class that contains another object as a member is using composition, a has-a relationship, whereas subclassing models is-a.",
      "Is-a relationships come from inheritance, and has-a relationships come from composition."],
     ["Composition models an is-a relationship and inheritance models a has-a relationship.",
      "Inheritance expresses has-a relationships such as a car having an engine.",
      "Composition and inheritance both model is-a relationships."]),
    ("A constructor initializes a newly created object and has no return type.",
     ["Constructors set up a new object when it is created and do not declare a return type.",
      "An object's constructor runs on creation to initialize it, and it has no return type, not even void.",
      "No return type is declared on a constructor, which exists to initialize new objects."],
     ["A constructor must return the newly created object explicitly with a declared return type.",
      "A constructor must declare void as its return type.",
      "Constructors are ordinary methods that are called manually after the object has already been used."]),
    ("A static method belongs to the class rather than to any particular instance.",
     ["Static methods are called on the class itself and do not need an object instance.",
      "A static method is associated with the class, not with individual objects.",
      "You can invoke a static method without creating an instance of the class."],
     ["A static method can only be called through an instance of the class.",
      "Each object has its own copy of a static method.",
      "Static methods always have access to the instance fields of the current object."]),
    ("Encapsulation is commonly implemented by making fields private and exposing them through public methods.",
     ["Keeping fields private and providing public getters and setters is a common way to implement encapsulation.",
      "Encapsulation is commonly achieved with private data members accessed via public methods.",
      "A common approach to encapsulation hides fields behind public accessor methods."],
     ["Encapsulation is achieved by making all fields public so other classes can modify them directly.",
      "Private fields in encapsulation can never be accessed, even through methods.",
      "Encapsulation prohibits classes from having any public methods."]),
])

cluster("OOP-PRINCIPLES-PATTERNS", "OOP", [
    ("The Liskov Substitution Principle says that objects of a subclass should be usable wherever the superclass is expected without breaking correctness.",
     ["LSP requires that subtypes can replace their base types without altering the correctness of the program.",
      "A subclass should be substitutable for its parent class without breaking the code that uses the parent.",
      "Under Liskov substitution, code written against a base type must keep working when handed a derived type."],
     ["The Liskov Substitution Principle allows a subclass to violate the superclass's behavioral contract.",
      "LSP says a subclass must never be used in place of its parent class.",
      "Liskov substitution states that classes should be open for extension but closed for modification."]),
    ("Dependency injection supplies an object's dependencies from outside rather than having the object create them itself.",
     ["With dependency injection, collaborators are passed into a class instead of being constructed inside it.",
      "A class receives its dependencies from the outside rather than instantiating them itself under dependency injection.",
      "DI hands an object the things it depends on instead of letting it create them."],
     ["Dependency injection requires every class to create its own dependencies internally.",
      "Dependency injection hard-codes concrete dependencies inside the class that uses them.",
      "Under dependency injection, an object must construct its dependencies in its own constructor."]),
    ("The Singleton pattern ensures a class has only one instance and provides a global access point to it.",
     ["A singleton restricts a class to a single instance that is globally accessible.",
      "Singleton guarantees one instance of a class and gives everyone a way to access it.",
      "Only one object of a singleton class exists, and it is reachable through a global access point."],
     ["The Singleton pattern allows an unlimited number of instances of a class.",
      "Singleton requires a new instance to be created every time it is requested.",
      "The Singleton pattern is about creating families of related objects without specifying their concrete classes."]),
    ("The Observer pattern lets objects subscribe to be notified automatically when another object's state changes.",
     ["In Observer, subscribers get notified whenever the subject's state changes.",
      "A subject keeps a list of observers and notifies them of changes.",
      "Observers register with a subject so they are updated automatically when it changes."],
     ["In the Observer pattern, observers must repeatedly poll the subject because it never notifies them.",
      "The Observer pattern prevents objects from being notified of state changes.",
      "Observers are not registered with the subject, so they are never notified."]),
    ("The Factory pattern creates objects without exposing the instantiation logic to the client.",
     ["A factory encapsulates object creation so clients do not need to know the concrete class being instantiated.",
      "In the Factory pattern, clients ask a factory for an object instead of invoking constructors directly.",
      "Object instantiation details are hidden from callers behind a factory."],
     ["The Factory pattern forces clients to instantiate concrete classes directly with new.",
      "A factory exposes all of its instantiation logic to the client.",
      "The Factory pattern ensures only one instance of a class exists."]),
])

# ============================== SECURITY ===================================
cluster("SEC-CRYPTO", "Security", [
    ("Hashing is a one-way function, so the original input cannot be feasibly recovered from the hash.",
     ["A cryptographic hash is not meant to be reversed to get the original data.",
      "You cannot feasibly recover the input from its hash value.",
      "Recovering the original message from a hash is computationally infeasible."],
     ["A hash can be decrypted with the right key to recover the original data.",
      "Hashing is reversible, which is why hashed data can be turned back into plaintext.",
      "A hash function is designed so that the original input is easy to compute from its output."]),
    ("Salting adds a unique random value to each password before hashing, so identical passwords produce different hashes.",
     ["A per-user random salt makes identical passwords hash to different values.",
      "Salted hashing means two users with the same password end up with different stored hashes.",
      "By mixing a unique random salt into each password before hashing, equal passwords end up with different digests."],
     ["Salting guarantees that two identical passwords will always have the same hash.",
      "A salt is a secret encryption key used to decrypt stored password hashes.",
      "Salting is applied after hashing and makes the hash reversible."]),
    ("Fast general-purpose hashes like MD5 or SHA-256 are unsuitable on their own for password storage; slow, adaptive functions like bcrypt or Argon2 are preferred.",
     ["For password storage, bcrypt or Argon2 are preferred over fast general-purpose hashes such as SHA-256.",
      "Deliberately slow password hashing functions such as bcrypt and Argon2 are better for storing passwords than plain fast hashes.",
      "Plain MD5 or SHA-256 is a poor choice for storing passwords compared with bcrypt or Argon2."],
     ["MD5 is the recommended algorithm for storing passwords because it is fast.",
      "Password hashing should be as fast as possible so that logins are quick, which is why SHA-256 beats bcrypt.",
      "Bcrypt is unsuitable for password storage because it is too slow."]),
    ("Symmetric encryption is typically much faster than asymmetric encryption, so it is used for bulk data.",
     ["Because symmetric ciphers are far faster than asymmetric ones, they are used to encrypt large amounts of data.",
      "Bulk data encryption relies on symmetric algorithms since they are much faster than asymmetric ones.",
      "Asymmetric cryptography is much slower than symmetric, so large payloads are encrypted symmetrically."],
     ["Asymmetric encryption is much faster than symmetric encryption, so it is used for bulk data.",
      "Symmetric encryption is too slow for large data, so asymmetric ciphers handle bulk encryption.",
      "Symmetric and asymmetric encryption have the same speed, so the choice for bulk data is arbitrary."]),
    ("In TLS, asymmetric cryptography is used to establish a shared session key, and symmetric encryption protects the bulk of the traffic.",
     ["TLS uses public-key methods during the handshake to agree on a session key, then uses symmetric encryption for the data.",
      "The TLS handshake relies on asymmetric cryptography to set up a key, and the application data is encrypted symmetrically.",
      "A shared session key is negotiated using asymmetric cryptography in TLS, and that key then encrypts the data symmetrically."],
     ["TLS encrypts all application data using the server's public key.",
      "TLS uses only symmetric keys that are shared in advance and never uses asymmetric cryptography.",
      "TLS uses asymmetric encryption for all application data and symmetric encryption only for the handshake."]),
    ("A digital signature is created with the signer's private key and verified with the corresponding public key.",
     ["To sign, the sender uses their private key; anyone can verify using the matching public key.",
      "Signatures are produced by the private key and checked with the public key.",
      "The private key signs and the public key verifies in a digital signature scheme."],
     ["A digital signature is created with the recipient's public key and verified with their private key.",
      "Digital signatures are created using the signer's public key and verified using their private key.",
      "A digital signature is created with a symmetric secret known to both parties."]),
    ("A digital signature provides integrity and authenticity but does not encrypt the message.",
     ["Signing a message shows it is authentic and unaltered, but the message itself is not encrypted.",
      "Digital signatures give integrity and authentication without providing confidentiality.",
      "A signed message can still be read by anyone because a digital signature does not encrypt it."],
     ["A digital signature encrypts the message so that only the recipient can read it.",
      "Digital signatures provide confidentiality but cannot detect modification of the message.",
      "A digital signature provides neither integrity nor authenticity."]),
    ("A certificate authority issues digital certificates that bind a public key to an identity.",
     ["Certificates signed by a CA tie a public key to the identity of its owner.",
      "A CA vouches for the link between an identity and a public key by issuing a certificate.",
      "The binding of a public key to an identity is attested by certificates issued by a certificate authority."],
     ["A certificate authority generates and stores everyone's private keys.",
      "A CA issues certificates that bind a password to a user's identity.",
      "A certificate authority's job is to encrypt traffic between client and server."]),
])

cluster("SEC-WEB-ATTACKS", "Security", [
    ("SQL injection happens when untrusted input is concatenated into a SQL query so that it is interpreted as SQL code.",
     ["User input that is mixed into a query string without proper handling can alter the query, which is SQL injection.",
      "SQL injection occurs when attacker-controlled data ends up being executed as part of a SQL statement.",
      "Building queries by concatenating raw user input lets the input be treated as SQL, causing injection."],
     ["SQL injection is an attack that injects JavaScript into a web page viewed by other users.",
      "SQL injection happens when the database server's encryption key is stolen.",
      "SQL injection only occurs when the user input is passed through parameterized queries."]),
    ("Parameterized queries prevent SQL injection by keeping user input separate from the SQL code.",
     ["Prepared statements with bound parameters treat input as data, not as SQL, which prevents injection.",
      "Using parameterized queries stops input from being interpreted as SQL commands.",
      "Separating the query structure from user-supplied values via parameters defends against SQL injection."],
     ["Parameterized queries make SQL injection easier because input is merged into the SQL text.",
      "Parameterized queries have no effect on SQL injection.",
      "Parameterized queries are vulnerable to SQL injection because the user input is concatenated into the SQL text."]),
    ("Cross-site scripting (XSS) lets an attacker inject malicious scripts that run in other users' browsers.",
     ["With XSS, an attacker gets their own script to run in the browsers of other users.",
      "XSS vulnerabilities allow malicious JavaScript to be executed in the browsers of visitors.",
      "Injected scripts executing in other users' browsers is what cross-site scripting is."],
     ["XSS is an attack in which SQL commands are injected into a database query.",
      "XSS executes malicious scripts only on the server and never in a user's browser.",
      "Cross-site scripting forces a logged-in user to submit an unwanted request without running any script."]),
    ("CSRF tricks a victim's authenticated browser into sending an unwanted request to a site where the victim is logged in.",
     ["In a CSRF attack, a user's logged-in browser is made to issue a request they did not intend.",
      "Cross-site request forgery abuses the victim's existing authenticated session to send forged requests.",
      "CSRF makes a victim's browser send an authenticated request to a site without the victim's intent."],
     ["CSRF injects malicious script into a vulnerable page so it runs in other users' browsers.",
      "CSRF works only when the victim is not logged in to the target site.",
      "CSRF steals the server's database by appending SQL to a query."]),
    ("Anti-CSRF tokens defend against CSRF by requiring a secret value in requests that an attacker's site cannot know.",
     ["A per-session unpredictable token that must accompany state-changing requests defeats forged cross-site requests.",
      "Requiring a secret token the attacker cannot guess in requests prevents CSRF.",
      "CSRF tokens work because a malicious site cannot obtain the secret value the server expects."],
     ["Anti-CSRF tokens are public values that attackers can read and add to forged requests easily.",
      "Anti-CSRF tokens protect against SQL injection, not forged requests.",
      "CSRF tokens are effective because they encrypt the user's password in each request."]),
])

cluster("SEC-ACCESS-CONTROL", "Security", [
    ("Authentication verifies who a user is, whereas authorization determines what that user is allowed to do.",
     ["Authentication answers 'who are you?' and authorization answers 'what can you do?'.",
      "Proving identity is authentication; deciding permissions is authorization.",
      "Authorization decides which resources an authenticated identity may access, while authentication establishes the identity."],
     ["Authentication determines what resources a user may access, and authorization verifies identity.",
      "Authorization verifies the user's password, whereas authentication assigns permissions.",
      "Authentication and authorization are different names for the same step."]),
    ("The principle of least privilege says each user or process should have only the minimum access needed to perform its task.",
     ["Least privilege means granting only the permissions required to do the job and no more.",
      "Accounts and processes should be limited to the minimum rights their task needs.",
      "Giving users only the access necessary for their work follows the principle of least privilege."],
     ["Least privilege means giving every user administrator rights so they never get blocked.",
      "The principle of least privilege recommends granting broad default access and removing it only after incidents.",
      "Under least privilege, processes should be given the maximum permissions available in case they need them later."]),
    ("Multi-factor authentication requires evidence from two or more different categories, such as something you know, something you have, or something you are.",
     ["MFA combines at least two distinct factor types, like a password, a device, or a biometric.",
      "Authentication is multi-factor when it draws on two or more independent categories such as knowledge, possession, and inherence.",
      "Two or more different types of credential, for example something you know and something you have, make up multi-factor authentication."],
     ["Entering a password and then a security question counts as two distinct factors for MFA.",
      "MFA means using one very long password in place of several credentials.",
      "Multi-factor authentication requires only one factor as long as it is complex."]),
    ("Role-based access control grants permissions to roles, and users obtain permissions by being assigned to roles.",
     ["In RBAC, permissions attach to roles and users receive them via role assignment.",
      "Users get access in RBAC by being given roles that carry the permissions.",
      "RBAC assigns permissions to roles rather than directly to individual users."],
     ["In RBAC, permissions are assigned individually to each user and roles are not used.",
      "RBAC assigns roles based on the IP address of the user.",
      "Role-based access control grants all users the same permissions regardless of their role."]),
])

# ============================== SOFTWARE ENGINEERING =======================
cluster("SE-TESTING", "Software Engineering", [
    ("Integration testing verifies that different modules or services work together correctly.",
     ["Integration testing focuses on whether combined modules interact correctly.",
      "Testing how separate components cooperate when combined is integration testing.",
      "The purpose of integration tests is to confirm that modules work correctly together."],
     ["Integration testing is concerned only with the code inside one module, never with how modules interact.",
      "Integration tests verify only the user interface and never module interactions.",
      "Integration testing tests each function in complete isolation with all dependencies removed."]),
    ("System testing validates the complete, integrated application against its specified requirements.",
     ["System tests exercise the whole integrated product to check it meets its requirements.",
      "In system testing, the full application is tested end to end against the requirements.",
      "Evaluating the fully integrated system for compliance with requirements is system testing."],
     ["System testing examines individual functions in isolation without the rest of the application.",
      "System testing is performed only on unfinished modules before integration.",
      "System testing ignores the specified requirements and examines only code style."]),
    ("Regression testing re-runs tests after changes to ensure that existing functionality has not broken.",
     ["Regression tests check that recent changes did not break previously working features.",
      "After a code change, regression testing confirms old behavior still works.",
      "Re-running existing tests after modifications to catch newly introduced breakages is regression testing."],
     ["Regression testing validates only brand-new features and never re-checks existing ones.",
      "Regression testing is run only once, before the first release, and not after changes.",
      "The goal of regression testing is to confirm that old features have been removed."]),
    ("Verification checks that the product is built according to its specification, while validation checks that it meets the user's actual needs.",
     ["Verification asks 'are we building the product right?' and validation asks 'are we building the right product?'.",
      "Verifying means conformance to specs; validating means fitness for the user's real needs.",
      "Checking against the specification is verification, and checking against what users actually need is validation."],
     ["Validation checks conformance to the specification, and verification checks that the user's real needs are met.",
      "Verification and validation are interchangeable terms for the same activity.",
      "Verification is the process of confirming that users are satisfied after deployment."]),
    ("Testing detects the presence of defects, whereas debugging is the process of locating and fixing their cause.",
     ["Testing reveals that a defect exists; debugging finds the root cause and corrects it.",
      "Finding and fixing the cause of a defect is debugging, while testing is what exposes defects.",
      "Tests expose failures; debugging diagnoses and repairs the underlying fault."],
     ["Debugging is the activity of designing test cases, while testing is fixing the cause of defects.",
      "Testing both finds and fixes defects, so debugging is unnecessary.",
      "Debugging is done only to show that no defects exist in the software."]),
    ("Black-box testing examines software behavior without knowledge of the internal code, while white-box testing uses knowledge of the internal structure.",
     ["In black-box testing the tester looks at inputs and outputs, whereas white-box testing relies on the code's internals.",
      "White-box tests are designed from the internal code structure; black-box tests are not.",
      "Black-box testers do not need to see the source code, but white-box testers do."],
     ["Black-box testing requires full access to the source code and white-box testing does not.",
      "White-box testing is based solely on external behavior, ignoring code structure.",
      "Black-box and white-box testing both require testers to read the source code."]),
    ("Code coverage measures how much of the code is executed by tests, but high coverage does not guarantee the absence of bugs.",
     ["Coverage reports the share of code exercised by tests, yet a high percentage still cannot guarantee freedom from defects.",
      "A high coverage figure tells you how much code ran during tests, not that the code is bug-free.",
      "Coverage measures executed code, and it is possible to have high coverage and still have bugs."],
     ["100% code coverage guarantees that the software contains no bugs.",
      "Code coverage measures how many bugs have been fixed rather than how much code is executed.",
      "Coverage is irrelevant to test suites since it measures nothing about the code."]),
])

cluster("SE-CICD", "Software Engineering", [
    ("Continuous Integration automatically builds and tests code each time changes are integrated into a shared repository.",
     ["With CI, every change integrated into the shared repo triggers an automated build and test run.",
      "CI means integrating code frequently and verifying each integration automatically with builds and tests.",
      "An automated build and test is run whenever code is integrated into the main repository in CI."],
     ["Continuous integration means code is merged only once per release, with all tests run manually.",
      "CI refers to automatically deploying every change to production without any building or testing.",
      "Continuous integration avoids automated builds and relies on developers to compile code by hand."]),
    ("Continuous Deployment automatically releases every change that passes the pipeline to production.",
     ["In continuous deployment, a change that passes all automated checks goes live without manual approval.",
      "Every build that clears the pipeline is deployed to production automatically under continuous deployment.",
      "Continuous deployment removes the manual release gate: passing changes are pushed to production automatically."],
     ["Continuous deployment requires a human to manually approve every production release.",
      "Continuous deployment never deploys code; it only runs unit tests.",
      "In continuous deployment, changes are deployed only a few times per year after a long freeze."]),
    ("Continuous Delivery keeps code in an always-releasable state, but the actual release to production is a manual decision.",
     ["With continuous delivery, the code is always ready to release, while pushing it to production is triggered by a person.",
      "Under continuous delivery, builds are kept deployable and a human chooses when to release.",
      "Continuous delivery readies every change for release, but a manual step triggers the production deployment."],
     ["Continuous delivery automatically pushes every passing change to production with no human decision.",
      "Continuous delivery keeps code in a state that cannot be released until a long manual QA phase ends.",
      "Continuous delivery means code is not required to be deployable until the release date."]),
])

cluster("SE-PROCESS", "Software Engineering", [
    ("Agile development delivers software in short iterations and welcomes changing requirements.",
     ["Agile teams work in short cycles and adapt to changing requirements.",
      "Iterative delivery in small increments with openness to requirement changes characterizes Agile.",
      "Under Agile, working software is produced in brief iterations while requirements are allowed to change."],
     ["Agile requires all requirements to be fixed up front and forbids change during development.",
      "Agile delivers the entire product in one release at the end of the project.",
      "Agile discourages iterative development in favor of a single long phase."]),
    ("The Waterfall model proceeds through sequential phases, and each phase generally completes before the next begins.",
     ["Waterfall is a linear, phase-by-phase model in which one stage finishes before the next starts.",
      "In Waterfall, requirements, design, implementation, and testing happen in order rather than in repeating cycles.",
      "A Waterfall project finishes each phase before starting the next one in sequence."],
     ["Waterfall repeats short iterations and delivers working software every two weeks.",
      "In Waterfall, all phases run in parallel and overlap completely.",
      "Waterfall places testing before requirements gathering."]),
    ("In Scrum, the Product Owner is responsible for managing the product backlog and its priorities.",
     ["The Product Owner orders and manages the Scrum product backlog.",
      "Scrum assigns ownership of the product backlog and prioritization to the Product Owner.",
      "Backlog management and priority decisions belong to the Product Owner in Scrum."],
     ["In Scrum, the Scrum Master is responsible for deciding backlog priorities.",
      "In Scrum, backlog priorities are decided by the developers, not by the Product Owner.",
      "Scrum has no role responsible for the product backlog."]),
])

cluster("SE-DESIGN-VCS", "Software Engineering", [
    ("High cohesion within modules and low coupling between modules is considered a sign of good design.",
     ["Good designs have modules that are internally focused and weakly dependent on one another.",
      "Well-designed software keeps related functionality together in a module while minimizing dependencies between modules.",
      "Strong cohesion and loose coupling are desirable design goals."],
     ["Good design aims for low cohesion and high coupling.",
      "High coupling between modules is a sign of good design because it ensures tight integration.",
      "Low cohesion within modules is desirable because it keeps each module's purpose broad."]),
    ("The Single Responsibility Principle states that a class should have only one reason to change.",
     ["Under SRP, a class should be responsible for one thing so there is a single reason to modify it.",
      "A class that follows the Single Responsibility Principle has exactly one reason to change.",
      "SRP says each class should have a single, well-defined responsibility."],
     ["The Single Responsibility Principle says a class should handle as many responsibilities as possible to avoid fragmentation.",
      "SRP states that classes should be open for extension and closed for modification.",
      "SRP requires every class to have many reasons to change so that it is flexible."]),
    ("In Git, a commit records a snapshot of the project, whereas a branch is a movable pointer to a commit.",
     ["A branch in Git is a lightweight movable pointer to a commit, and a commit is a recorded snapshot.",
      "Commits hold snapshots of the project; branches are named pointers that move forward as new commits are added.",
      "Git commits are snapshots and branches are just references to commits."],
     ["A Git branch is a full copy of the repository's files, and a commit is a pointer to a branch.",
      "A commit in Git is a movable pointer to a branch, and a branch is a snapshot of the code.",
      "In Git, a branch stores a complete duplicate of all history while a commit is not a snapshot."]),
])


# ---------------------------------------------------------------------------
# Builders
# ---------------------------------------------------------------------------
def _rec(premise, hypothesis, label, domain, claim_id, cluster_id, pair_type):
    return {"premise": premise, "hypothesis": hypothesis, "label": label,
            "domain": domain, "claim_id": claim_id, "cluster_id": cluster_id,
            "pair_type": pair_type}


def build_legacy_examples():
    """All original examples, unchanged, same premise/hypothesis orientation."""
    out = []
    for idx, item in enumerate(LEGACY_SEED_ITEMS):
        claim, dom, cid = item["claim"], legacy_domain(item["claim"]), f"LEG_{idx:03d}"
        for key, label in (("entailing", "entailment"),
                           ("contradicting", "contradiction"),
                           ("neutral_hard", "neutral")):
            for sent in item[key]:
                out.append(_rec(sent, claim, label, dom, cid, "LEGACY", "legacy"))
    return out


def _round_robin_neutral(siblings, rng, k):
    """True sibling statements, one per sibling in turn, for maximum variety."""
    pools = []
    for s in siblings:
        texts = [s["claim"]] + list(s["ent"])
        rng.shuffle(texts)
        pools.append(texts)
    rng.shuffle(pools)
    out = []
    while len(out) < k and any(pools):
        for texts in pools:
            if texts and len(out) < k:
                out.append(texts.pop())
    return out


def build_new_examples():
    out, counters = [], Counter()
    for cl in CLUSTERS:
        dom = cl["domain"]
        entries = []
        for claim, ent, con in cl["claims"]:
            counters[dom] += 1
            assert len(ent) >= 3 and len(con) >= 3, claim
            entries.append({"claim": claim, "ent": ent, "con": con,
                            "id": f"{DOMAIN_PREFIX[dom]}_{counters[dom]:03d}"})
        assert len(entries) >= 3, f"cluster {cl['id']} needs >=3 claims for hard negatives"
        for e in entries:
            rng = random.Random(f"{SEED}:{e['id']}")
            sibs = [s for s in entries if s is not e]
            mk = lambda p, h, lab, pt: out.append(_rec(p, h, lab, dom, e["id"], cl["id"], pt))

            for p in e["ent"]:
                mk(p, e["claim"], "entailment", "primary")
            for p in e["con"]:
                mk(p, e["claim"], "contradiction", "primary")

            pairs = [(a, b) for a in e["ent"] for b in e["ent"] if a != b]
            for a, b in rng.sample(pairs, min(N_PARA_PARA, len(pairs))):
                mk(a, b, "entailment", "para_to_para")

            pairs = [(a, c) for a in e["ent"] for c in e["con"]]
            for a, c in rng.sample(pairs, min(N_PARA_FALSE, len(pairs))):
                mk(a, c, "contradiction", "para_to_false")

            prem = _round_robin_neutral(sibs, rng, N_NEUTRAL_PRIMARY + N_NEUTRAL_CROSS)
            for p in prem[:N_NEUTRAL_PRIMARY]:
                mk(p, e["claim"], "neutral", "sibling_to_claim")
            for p in prem[N_NEUTRAL_PRIMARY:]:
                mk(p, rng.choice(e["ent"]), "neutral", "sibling_to_para")
    return out


# ---------------------------------------------------------------------------
# Quality filters
# ---------------------------------------------------------------------------
def _norm(s):
    return " ".join(s.lower().split())


def _tokens(s):
    return set(re.findall(r"[a-z0-9']+", s.lower()))


def _jaccard(a, b):
    return len(a & b) / max(1, len(a | b))


def clean(examples):
    """Drop exact/near duplicates and degenerate pairs. Legacy rows are never dropped."""
    seen, kept, groups = {}, [], defaultdict(list)
    dropped = Counter()
    for ex in examples:
        legacy = ex["pair_type"] == "legacy"
        key = (_norm(ex["premise"]), _norm(ex["hypothesis"]))
        if key in seen:
            if seen[key] != ex["label"]:
                print(f"WARNING: conflicting labels for pair: {ex['premise'][:60]!r}")
                if not legacy:
                    dropped["label_conflict"] += 1
                    continue
            else:
                dropped["exact_duplicate"] += 1
                continue
        if key[0] == key[1] and not legacy:
            dropped["premise_equals_hypothesis"] += 1
            continue
        if not legacy:
            g = (key[1], ex["label"])
            t = _tokens(ex["premise"])
            if any(_jaccard(t, pt) >= NEAR_DUP_JACCARD for pt in groups[g]):
                dropped["near_duplicate"] += 1
                continue
        groups[(key[1], ex["label"])].append(_tokens(ex["premise"]))
        seen[key] = ex["label"]
        kept.append(ex)
    return kept, dropped


# ---------------------------------------------------------------------------
# Splitting
# ---------------------------------------------------------------------------
def split_dataset(examples, mode, rng):
    if mode == "example":                      # original behaviour
        ex = examples[:]
        rng.shuffle(ex)
        cut = int(len(ex) * (1 - TEST_FRACTION))
        return ex[:cut], ex[cut:]

    key_fn = (lambda e: e["claim_id"]) if mode == "claim" else (lambda e: e["cluster_id"] if e["cluster_id"] != "LEGACY" else e["claim_id"])
    by_domain = defaultdict(lambda: defaultdict(list))
    for e in examples:
        by_domain[e["domain"]][key_fn(e)].append(e)
    train, test = [], []
    for dom in sorted(by_domain):
        groups = by_domain[dom]
        keys = sorted(groups)
        rng.shuffle(keys)
        target = TEST_FRACTION * sum(len(v) for v in groups.values())
        n_test = 0
        for k in keys:
            if n_test < target:
                test.extend(groups[k]); n_test += len(groups[k])
            else:
                train.extend(groups[k])
    rng.shuffle(train); rng.shuffle(test)
    return train, test


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def build_examples():
    legacy = build_legacy_examples()
    new = build_new_examples()
    cleaned, dropped = clean(legacy + new)
    legacy_keys = {(e["premise"], e["hypothesis"], e["label"]) for e in legacy}
    final_keys = {(e["premise"], e["hypothesis"], e["label"]) for e in cleaned}
    missing = legacy_keys - final_keys
    assert not missing, f"{len(missing)} legacy examples were lost!"
    return legacy, new, cleaned, dropped


def _strip(ex):
    return {"premise": ex["premise"], "hypothesis": ex["hypothesis"], "label": ex["label"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split-mode", choices=["claim", "cluster", "example"], default="claim",
                    help="claim: hold out whole claims (default, no claim leakage); "
                         "cluster: hold out whole clusters; example: original random split")
    ap.add_argument("--out-dir", default=str(Path(__file__).parent / "data"))
    args = ap.parse_args()

    legacy, new, examples, dropped = build_examples()
    train_set, test_set = split_dataset(examples, args.split_mode, random.Random(SEED))

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    dump = lambda name, data: (out_dir / name).write_text(
        json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    dump("train.json", [_strip(e) for e in train_set])
    dump("test.json", [_strip(e) for e in test_set])
    dump("train_with_meta.json", train_set)
    dump("test_with_meta.json", test_set)

    label_counts = Counter(e["label"] for e in examples)
    domain_counts = Counter(e["domain"] for e in examples)
    dom_label = {d: dict(Counter(e["label"] for e in examples if e["domain"] == d)) for d in domain_counts}
    n_legacy_claims = len(LEGACY_SEED_ITEMS)
    n_new_claims = sum(len(c["claims"]) for c in CLUSTERS)
    stats = {
        "legacy_seed_claims": n_legacy_claims, "new_seed_claims": n_new_claims,
        "legacy_examples": len(legacy), "new_examples_before_cleaning": len(new),
        "total_examples": len(examples), "train": len(train_set), "test": len(test_set),
        "split_mode": args.split_mode, "labels": dict(label_counts),
        "domains": dict(domain_counts), "domain_label_counts": dom_label,
        "dropped_by_filters": dict(dropped),
        "legacy_label_counts": dict(Counter(e["label"] for e in legacy)),
    }
    dump("dataset_stats.json", stats)

    print(f"Seed claims: {n_legacy_claims} legacy + {n_new_claims} new = {n_legacy_claims + n_new_claims}")
    print(f"Legacy examples preserved: {len(legacy)}  {stats['legacy_label_counts']}")
    print(f"Total examples: {len(examples)}   (dropped by filters: {dict(dropped)})")
    print(f"Train: {len(train_set)}  |  Test: {len(test_set)}  (split mode: {args.split_mode})")
    print(f"Label distribution: {dict(label_counts)}")
    in_scope_total = sum(domain_counts[d] for d in IN_SCOPE)
    for d in IN_SCOPE + [OUT_OF_SCOPE]:
        if domain_counts[d]:
            share = f"{100 * domain_counts[d] / in_scope_total:.1f}% of in-scope" if d in IN_SCOPE else "kept, excluded from balance"
            print(f"  {d:<24}{domain_counts[d]:>5}  {share}  {dom_label[d]}")


if __name__ == "__main__":
    main()