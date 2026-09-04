"""
Synthetic domain-specific NLI dataset generator for EvalNLP.

Generates (premise, hypothesis, label) triples covering technical/CS interview
answers, specifically targeting the failure modes we empirically observed in
base NLI models: implicit-knowledge contradictions, quantifier flips, and
topically-similar-but-factually-distinct hard negatives.

Labels: "entailment" | "contradiction" | "neutral"
"""
import json
import random
from pathlib import Path

random.seed(42)  # reproducibility - cite this in the paper

# ---------------------------------------------------------------------------
# Seed rubric claims across multiple CS domains (DSA, Networking, DBMS, OS).
# Each entry: (claim, correct_paraphrases, wrong_negations, unrelated_but_similar_domain)
# ---------------------------------------------------------------------------

SEED_ITEMS = [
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
# Generic contradiction templates - applied on top of seed claims to generate
# additional synthetic contradictions beyond the hand-written ones above.
# This is the "quantifier flip" / "false causal claim" augmentation strategy.
# ---------------------------------------------------------------------------

def build_examples():
    examples = []

    for item in SEED_ITEMS:
        claim = item["claim"]

        for sent in item["entailing"]:
            examples.append({"premise": sent, "hypothesis": claim, "label": "entailment"})

        for sent in item["contradicting"]:
            examples.append({"premise": sent, "hypothesis": claim, "label": "contradiction"})

        for sent in item["neutral_hard"]:
            examples.append({"premise": sent, "hypothesis": claim, "label": "neutral"})

    return examples


def main():
    examples = build_examples()
    random.shuffle(examples)

    # 80/20 train/test split
    split_idx = int(len(examples) * 0.8)
    train_set = examples[:split_idx]
    test_set = examples[split_idx:]

    out_dir = Path(__file__).parent / "data"
    out_dir.mkdir(exist_ok=True)

    with open(out_dir / "train.json", "w") as f:
        json.dump(train_set, f, indent=2)

    with open(out_dir / "test.json", "w") as f:
        json.dump(test_set, f, indent=2)

    label_counts = {}
    for ex in examples:
        label_counts[ex["label"]] = label_counts.get(ex["label"], 0) + 1

    print(f"Total examples: {len(examples)}")
    print(f"Train: {len(train_set)}  |  Test: {len(test_set)}")
    print(f"Label distribution: {label_counts}")


if __name__ == "__main__":
    main()