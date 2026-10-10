"""
Seeds the database with a realistic question bank across multiple CS domains
and all three question types (definition, compare, coding). Run this once
to populate demo-ready data instead of relying on ad-hoc Swagger testing.

Usage: python -m scripts.seed_data
"""
from app.core.database import SessionLocal, Base, engine
from app.models.question import Question
from app.models import user, evaluation, follow_up  # noqa: F401 - ensure all tables registered

Base.metadata.create_all(bind=engine)

QUESTIONS = [
    # ---------------- DSA — definition ----------------
    {
        "title": "What is a hash table?",
        "question_type": "definition",
        "prompt_text": "Explain what a hash table is and how it handles collisions.",
        "domain": "DSA",
        "rubric": [
            {"concept": "key-value mapping via hash function", "claim": "A hash table maps keys to array indices using a hash function.", "weight": 0.5, "follow_up_prompt": "How does a hash table use a hash function to store data?"},
            {"concept": "collision handling", "claim": "Hash collisions are handled using chaining or open addressing.", "weight": 0.5, "follow_up_prompt": "What happens when two different keys hash to the same index in a hash table?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is recursion?",
        "question_type": "definition",
        "prompt_text": "Explain recursion and what makes it terminate correctly.",
        "domain": "DSA",
        "rubric": [
            {"concept": "self-referential function calls", "claim": "Recursion is when a function calls itself to solve smaller instances of a problem.", "weight": 0.5, "follow_up_prompt": "What does it mean for a function to be recursive?"},
            {"concept": "base case requirement", "claim": "Recursion requires a base case to terminate and avoid infinite function calls.", "weight": 0.5, "follow_up_prompt": "Why does a recursive function need a base case?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is Big-O notation?",
        "question_type": "definition",
        "prompt_text": "Explain what Big-O notation represents.",
        "domain": "DSA",
        "rubric": [
            {"concept": "upper bound on growth rate", "claim": "Big-O notation describes the upper bound on an algorithm's growth rate as input size increases.", "weight": 1.0, "follow_up_prompt": "What does Big-O notation tell you about an algorithm's performance as input grows?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is dynamic programming?",
        "question_type": "definition",
        "prompt_text": "Explain the core idea behind dynamic programming.",
        "domain": "DSA",
        "rubric": [
            {"concept": "overlapping subproblems stored", "claim": "Dynamic programming solves problems by breaking them into overlapping subproblems and storing their results.", "weight": 1.0, "follow_up_prompt": "Why does dynamic programming store the results of subproblems?"},
        ],
        "test_cases": None,
    },
    {
        "title": "How does breadth-first search work?",
        "question_type": "definition",
        "prompt_text": "Explain how breadth-first search (BFS) traverses a graph.",
        "domain": "DSA",
        "rubric": [
            {"concept": "level-order traversal using a queue", "claim": "Breadth-first search explores all neighbors of a node before moving to the next level, using a queue.", "weight": 1.0, "follow_up_prompt": "What data structure does BFS use, and why does it visit nodes level by level?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is a min-heap?",
        "question_type": "definition",
        "prompt_text": "Explain what a min-heap is.",
        "domain": "DSA",
        "rubric": [
            {"concept": "complete binary tree", "claim": "A min-heap is a complete binary tree.", "weight": 0.4, "follow_up_prompt": "What is the shape of a min-heap?"},
            {"concept": "parent <= children", "claim": "In a min-heap, every parent is less than or equal to its children.", "weight": 0.3, "follow_up_prompt": "How does a parent compare to its children in a min-heap?"},
            {"concept": "minimum at root", "claim": "The smallest element of a min-heap is at the root.", "weight": 0.3, "follow_up_prompt": "Where is the smallest element in a min-heap?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is a greedy algorithm?",
        "question_type": "definition",
        "prompt_text": "Explain what a greedy algorithm is.",
        "domain": "DSA",
        "rubric": [
            {"concept": "locally optimal choice", "claim": "A greedy algorithm makes the locally optimal choice at each step.", "weight": 0.5, "follow_up_prompt": "What choice does a greedy algorithm make at each step?"},
            {"concept": "never reconsiders choices", "claim": "A greedy algorithm does not reconsider choices it has already made.", "weight": 0.5, "follow_up_prompt": "Does a greedy algorithm go back and change earlier choices?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is the BST left-subtree property?",
        "question_type": "definition",
        "prompt_text": "Explain the ordering property of the left subtree in a binary search tree.",
        "domain": "DSA",
        "rubric": [
            {"concept": "left subtree holds smaller values", "claim": "In a binary search tree, the left subtree of a node contains only values smaller than the node's value.", "weight": 1.0, "follow_up_prompt": "What values are allowed in the left subtree of a node in a BST?"},
        ],
        "test_cases": None,
    },

    {
        "title": "Stack vs Queue",
        "question_type": "compare",
        "prompt_text": "Compare the ordering behavior of a stack and a queue.",
        "domain": "DSA",
        "rubric": [
            {"concept": "stack is LIFO", "claim": "A stack follows Last-In-First-Out order.", "weight": 0.5, "side": "Stack", "follow_up_prompt": "In what order does a stack remove elements?"},
            {"concept": "queue is FIFO", "claim": "A queue follows First-In-First-Out order.", "weight": 0.5, "side": "Queue", "follow_up_prompt": "In what order does a queue remove elements?"},
        ],
        "test_cases": None,
    },
    {
        "title": "Array vs Linked List",
        "question_type": "compare",
        "prompt_text": "Compare arrays and linked lists in terms of access and insertion.",
        "domain": "DSA",
        "rubric": [
            {"concept": "array index access", "claim": "Array elements can be accessed by index in constant time.", "weight": 0.25, "side": "Array", "follow_up_prompt": "How fast is index access in an array?"},
            {"concept": "array insertion shifts", "claim": "Inserting an element in the middle of an array requires shifting later elements.", "weight": 0.25, "side": "Array", "follow_up_prompt": "What must happen to other elements when you insert in the middle of an array?"},
            {"concept": "list traversal", "claim": "Accessing an element in a linked list requires traversing from the head.", "weight": 0.25, "side": "Linked List", "follow_up_prompt": "How do you reach the nth element of a linked list?"},
            {"concept": "list pointer insertion", "claim": "A linked list can insert a node in constant time when given the previous node.", "weight": 0.25, "side": "Linked List", "follow_up_prompt": "How fast can a linked list insert after a known node?"},
        ],
        "test_cases": None,
    },

    # ---------------- Networking ----------------
    {
        "title": "What does TCP guarantee?",
        "question_type": "definition",
        "prompt_text": "Explain what TCP guarantees about data delivery.",
        "domain": "Networking",
        "rubric": [
            {"concept": "reliable delivery", "claim": "TCP delivers data reliably by retransmitting lost packets.", "weight": 0.5, "follow_up_prompt": "What does TCP do when a packet is lost?"},
            {"concept": "ordered delivery", "claim": "TCP delivers data to the receiver in the order it was sent.", "weight": 0.5, "follow_up_prompt": "In what order does TCP deliver data to the application?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is HTTP statelessness?",
        "question_type": "definition",
        "prompt_text": "Explain what it means for HTTP to be a stateless protocol.",
        "domain": "Networking",
        "rubric": [
            {"concept": "requests are independent", "claim": "Each HTTP request is handled independently of previous requests.", "weight": 0.5, "follow_up_prompt": "Does an HTTP server remember previous requests by default?"},
            {"concept": "cookies or sessions add state", "claim": "Cookies or sessions can be used to maintain state across HTTP requests.", "weight": 0.5, "follow_up_prompt": "How can a web application keep track of a user across HTTP requests?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is the purpose of DNS?",
        "question_type": "definition",
        "prompt_text": "Explain what the Domain Name System does.",
        "domain": "Networking",
        "rubric": [
            {"concept": "names to IP addresses", "claim": "DNS translates domain names into IP addresses.", "weight": 0.5, "follow_up_prompt": "What does DNS translate?"},
            {"concept": "caching reduces lookups", "claim": "DNS responses are cached to reduce lookup time.", "weight": 0.5, "follow_up_prompt": "How does DNS reduce the time of repeated lookups?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What does load balancing do?",
        "question_type": "definition",
        "prompt_text": "Explain the purpose of load balancing in a networked system.",
        "domain": "Networking",
        "rubric": [
            {"concept": "distributes requests", "claim": "A load balancer distributes incoming requests across multiple servers.", "weight": 0.4, "follow_up_prompt": "What does a load balancer do with incoming requests?"},
            {"concept": "avoids single-server overload", "claim": "Load balancing prevents any single server from being overloaded.", "weight": 0.3, "follow_up_prompt": "What problem does load balancing prevent for individual servers?"},
            {"concept": "availability on failure", "claim": "A load balancer can improve availability by routing traffic away from failed servers.", "weight": 0.3, "follow_up_prompt": "What does a load balancer do when a server fails?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What HTTP methods does REST use?",
        "question_type": "definition",
        "prompt_text": "Explain how REST APIs use standard HTTP methods.",
        "domain": "Networking",
        "rubric": [
            {"concept": "GET retrieves", "claim": "In REST, the GET method retrieves a resource.", "weight": 0.4, "follow_up_prompt": "Which HTTP method does a REST API use to read a resource?"},
            {"concept": "POST creates", "claim": "In REST, the POST method creates a new resource.", "weight": 0.3, "follow_up_prompt": "Which HTTP method does a REST API typically use to create a resource?"},
            {"concept": "DELETE removes", "claim": "In REST, the DELETE method removes a resource.", "weight": 0.3, "follow_up_prompt": "Which HTTP method does a REST API use to remove a resource?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What do HTTP status codes 404 and 500 mean?",
        "question_type": "definition",
        "prompt_text": "Explain what the HTTP status codes 404 and 500 indicate.",
        "domain": "Networking",
        "rubric": [
            {"concept": "404 not found", "claim": "HTTP status code 404 means the requested resource was not found.", "weight": 0.5, "follow_up_prompt": "What does a 404 response mean?"},
            {"concept": "500 server error", "claim": "HTTP status code 500 means an internal server error occurred.", "weight": 0.5, "follow_up_prompt": "What does a 500 response mean?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What does the CAP theorem state?",
        "question_type": "definition",
        "prompt_text": "Explain what the CAP theorem says about distributed systems.",
        "domain": "Networking",
        "rubric": [
            {"concept": "at most two of consistency/availability/partition tolerance", "claim": "The CAP theorem states a distributed system can only guarantee two of consistency, availability, and partition tolerance at once.", "weight": 1.0, "follow_up_prompt": "According to the CAP theorem, how many of consistency, availability, and partition tolerance can a distributed system guarantee at the same time?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is the TCP three-way handshake?",
        "question_type": "definition",
        "prompt_text": "Explain what the TCP three-way handshake is and why it is used.",
        "domain": "Networking",
        "rubric": [
            {"concept": "SYN, SYN-ACK, ACK", "claim": "The TCP three-way handshake exchanges SYN, SYN-ACK and ACK messages.", "weight": 0.5, "follow_up_prompt": "Which three messages make up the TCP handshake?"},
            {"concept": "before data transfer", "claim": "The TCP handshake establishes a connection before any data is transmitted.", "weight": 0.5, "follow_up_prompt": "When does the three-way handshake happen relative to data transfer?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What does HTTPS add to HTTP?",
        "question_type": "definition",
        "prompt_text": "Explain what HTTPS provides compared with plain HTTP.",
        "domain": "Networking",
        "rubric": [
            {"concept": "encrypts with TLS", "claim": "HTTPS encrypts HTTP traffic using TLS.", "weight": 0.5, "follow_up_prompt": "How does HTTPS protect the data in transit?"},
            {"concept": "authenticates server", "claim": "HTTPS lets the client verify the server's identity using a certificate.", "weight": 0.5, "follow_up_prompt": "How does a client verify the server it connects to over HTTPS?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is NAT?",
        "question_type": "definition",
        "prompt_text": "Explain what Network Address Translation (NAT) does.",
        "domain": "Networking",
        "rubric": [
            {"concept": "translates private to public", "claim": "NAT translates private IP addresses to a public IP address.", "weight": 0.5, "follow_up_prompt": "What kind of addresses does NAT translate?"},
            {"concept": "shares one public IP", "claim": "NAT allows multiple devices to share a single public IP address.", "weight": 0.5, "follow_up_prompt": "How can many devices on a home network use one public IP?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is the difference between latency and bandwidth?",
        "question_type": "definition",
        "prompt_text": "Explain latency and bandwidth.",
        "domain": "Networking",
        "rubric": [
            {"concept": "latency is delay", "claim": "Latency is the time it takes for data to travel from source to destination.", "weight": 0.5, "follow_up_prompt": "What does latency measure?"},
            {"concept": "bandwidth is capacity", "claim": "Bandwidth is the maximum amount of data that can be transferred per unit of time.", "weight": 0.5, "follow_up_prompt": "What does bandwidth measure?"},
        ],
        "test_cases": None,
    },
    {
        "title": "TCP vs UDP",
        "question_type": "compare",
        "prompt_text": "Compare TCP and UDP in terms of reliability and connection model.",
        "domain": "Networking",
        "rubric": [
            {"concept": "TCP connection-oriented", "claim": "TCP is connection-oriented.", "weight": 0.25, "side": "TCP", "follow_up_prompt": "Does TCP establish a connection before sending data?"},
            {"concept": "TCP reliability", "claim": "TCP guarantees delivery of data.", "weight": 0.25, "side": "TCP", "follow_up_prompt": "What does TCP guarantee about data delivery?"},
            {"concept": "UDP connectionless", "claim": "UDP is connectionless.", "weight": 0.25, "side": "UDP", "follow_up_prompt": "Does UDP establish a connection before sending data?"},
            {"concept": "UDP no guarantee", "claim": "UDP does not guarantee delivery of packets.", "weight": 0.25, "side": "UDP", "follow_up_prompt": "What does UDP guarantee about packet delivery?"},
        ],
        "test_cases": None,
    },
    {
        "title": "Router vs Switch",
        "question_type": "compare",
        "prompt_text": "Compare a router and a switch.",
        "domain": "Networking",
        "rubric": [
            {"concept": "router between networks", "claim": "A router forwards packets between different networks.", "weight": 0.25, "side": "Router", "follow_up_prompt": "What does a router connect?"},
            {"concept": "router IP addresses", "claim": "A router makes forwarding decisions using IP addresses.", "weight": 0.25, "side": "Router", "follow_up_prompt": "What kind of address does a router use to forward traffic?"},
            {"concept": "switch within LAN", "claim": "A switch connects devices within the same local network.", "weight": 0.25, "side": "Switch", "follow_up_prompt": "What does a switch connect?"},
            {"concept": "switch MAC addresses", "claim": "A switch forwards frames using MAC addresses.", "weight": 0.25, "side": "Switch", "follow_up_prompt": "What kind of address does a switch use to forward traffic?"},
        ],
        "test_cases": None,
    },
    {
        "title": "GET vs POST",
        "question_type": "compare",
        "prompt_text": "Compare the HTTP GET and POST methods.",
        "domain": "Networking",
        "rubric": [
            {"concept": "GET retrieves data", "claim": "GET requests retrieve data without changing server state.", "weight": 0.25, "side": "GET", "follow_up_prompt": "What is a GET request used for?"},
            {"concept": "GET parameters in URL", "claim": "GET requests send their parameters in the URL.", "weight": 0.25, "side": "GET", "follow_up_prompt": "Where do GET requests carry their parameters?"},
            {"concept": "POST sends data", "claim": "POST requests send data in the request body to create or process a resource.", "weight": 0.25, "side": "POST", "follow_up_prompt": "What is a POST request used for?"},
            {"concept": "POST body", "claim": "POST requests carry their data in the request body.", "weight": 0.25, "side": "POST", "follow_up_prompt": "Where do POST requests carry their data?"},
        ],
        "test_cases": None,
    },


    # ---------------- DBMS ----------------
    {
        "title": "What are ACID properties?",
        "question_type": "definition",
        "prompt_text": "Explain the ACID properties of a database transaction.",
        "domain": "DBMS",
        "rubric": [
            {"concept": "atomicity", "claim": "Atomicity means a transaction is executed completely or not at all.", "weight": 0.4, "follow_up_prompt": "What does atomicity guarantee about a transaction?"},
            {"concept": "isolation", "claim": "Isolation means concurrent transactions do not interfere with each other.", "weight": 0.3, "follow_up_prompt": "What does isolation guarantee about concurrent transactions?"},
            {"concept": "durability", "claim": "Durability means committed changes persist even after a system failure.", "weight": 0.3, "follow_up_prompt": "What does durability guarantee about committed data?"},
        ],
        "test_cases": None,
    },
    {
        "title": "Normalization vs Denormalization",
        "question_type": "compare",
        "prompt_text": "Compare normalization and denormalization in relational databases.",
        "domain": "DBMS",
        "rubric": [
            {"concept": "normalization reduces redundancy", "claim": "Normalization reduces data redundancy.", "weight": 0.25, "side": "Normalization", "follow_up_prompt": "What problem does normalization solve in a relational database?"},
            {"concept": "normalization splits tables", "claim": "Normalization organizes data into multiple related tables.", "weight": 0.25, "side": "Normalization", "follow_up_prompt": "How does normalization organize data?"},
            {"concept": "denormalization adds redundancy", "claim": "Denormalization intentionally adds redundant data.", "weight": 0.25, "side": "Denormalization", "follow_up_prompt": "What does denormalization do to data redundancy?"},
            {"concept": "denormalization speeds reads", "claim": "Denormalization improves read performance by reducing the need for joins.", "weight": 0.25, "side": "Denormalization", "follow_up_prompt": "Why might a database be denormalized?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What does indexing trade off?",
        "question_type": "definition",
        "prompt_text": "Explain the trade-off involved in adding an index to a database column.",
        "domain": "DBMS",
        "rubric": [
            {"concept": "faster reads", "claim": "Indexing a column speeds up read queries on that column.", "weight": 0.4, "follow_up_prompt": "What do you gain when you add an index to a column?"},
            {"concept": "slower writes", "claim": "Indexing slows down write operations such as inserts and updates.", "weight": 0.3, "follow_up_prompt": "What do you give up in write performance when you add an index?"},
            {"concept": "extra storage", "claim": "Indexes require additional storage space.", "weight": 0.3, "follow_up_prompt": "What resource cost does an index have besides write speed?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is a database view?",
        "question_type": "definition",
        "prompt_text": "Explain what a view is in a relational database.",
        "domain": "DBMS",
        "rubric": [
            {"concept": "virtual table from a query", "claim": "A view is a virtual table defined by a query.", "weight": 0.5, "follow_up_prompt": "What is a database view defined by?"},
            {"concept": "does not store data itself", "claim": "A standard view does not store its own copy of the data.", "weight": 0.5, "follow_up_prompt": "Does a regular view keep its own copy of the data?"},
        ],
        "test_cases": None,
    },
    {
        "title": "Relational vs NoSQL databases",
        "question_type": "compare",
        "prompt_text": "Compare relational databases and NoSQL databases.",
        "domain": "DBMS",
        "rubric": [
            {"concept": "relational tables", "claim": "Relational databases store data in tables of rows and columns.", "weight": 0.25, "side": "Relational", "follow_up_prompt": "How do relational databases store data?"},
            {"concept": "relational fixed schema", "claim": "Relational databases enforce a predefined schema.", "weight": 0.25, "side": "Relational", "follow_up_prompt": "Do relational databases require a schema to be defined in advance?"},
            {"concept": "NoSQL flexible schema", "claim": "NoSQL databases do not require a fixed schema.", "weight": 0.25, "side": "NoSQL", "follow_up_prompt": "Do NoSQL databases require a fixed schema?"},
            {"concept": "NoSQL horizontal scaling", "claim": "NoSQL databases are often designed to scale horizontally.", "weight": 0.25, "side": "NoSQL", "follow_up_prompt": "How are NoSQL databases typically scaled?"},
        ],
        "test_cases": None,
    },
    {
        "title": "DELETE vs TRUNCATE",
        "question_type": "compare",
        "prompt_text": "Compare the SQL DELETE and TRUNCATE commands.",
        "domain": "DBMS",
        "rubric": [
            {"concept": "DELETE with WHERE", "claim": "DELETE can remove specific rows using a WHERE clause.", "weight": 0.5, "side": "DELETE", "follow_up_prompt": "Can DELETE remove only some of the rows?"},
            {"concept": "TRUNCATE all rows", "claim": "TRUNCATE removes all rows from a table.", "weight": 0.5, "side": "TRUNCATE", "follow_up_prompt": "Which rows does TRUNCATE remove?"},
        ],
        "test_cases": None,
    },
    {
        "title": "Primary key vs Unique key",
        "question_type": "compare",
        "prompt_text": "Compare a primary key and a unique key.",
        "domain": "DBMS",
        "rubric": [
            {"concept": "primary key not null", "claim": "A primary key does not allow NULL values.", "weight": 0.25, "side": "Primary key", "follow_up_prompt": "Can a primary key column contain NULL?"},
            {"concept": "one primary key", "claim": "A table can have only one primary key.", "weight": 0.25, "side": "Primary key", "follow_up_prompt": "How many primary keys can a table have?"},
            {"concept": "unique key allows null", "claim": "A unique key can allow NULL values.", "weight": 0.25, "side": "Unique key", "follow_up_prompt": "Can a unique key column contain NULL?"},
            {"concept": "many unique keys", "claim": "A table can have multiple unique keys.", "weight": 0.25, "side": "Unique key", "follow_up_prompt": "How many unique keys can a table have?"},
        ],
        "test_cases": None,
    },

    # ---------------- OS ----------------
    {
        "title": "What causes a deadlock?",
        "question_type": "definition",
        "prompt_text": "Explain what a deadlock is in the context of operating systems.",
        "domain": "OS",
        "rubric": [
            {"concept": "processes blocked forever", "claim": "In a deadlock, processes are blocked forever.", "weight": 0.4, "follow_up_prompt": "What happens to the processes involved in a deadlock?"},
            {"concept": "each waits for another's resource", "claim": "In a deadlock, each process waits for a resource held by another process.", "weight": 0.3, "follow_up_prompt": "What is each process in a deadlock waiting for?"},
            {"concept": "circular wait condition", "claim": "Circular wait is one of the necessary conditions for a deadlock.", "weight": 0.3, "follow_up_prompt": "Name one condition that must hold for a deadlock to occur."},
        ],
        "test_cases": None,
    },
    {
        "title": "What is a memory leak?",
        "question_type": "definition",
        "prompt_text": "Explain what a memory leak is and what effect it has.",
        "domain": "OS",
        "rubric": [
            {"concept": "memory never released", "claim": "A memory leak occurs when allocated memory is never released.", "weight": 0.5, "follow_up_prompt": "What is a memory leak?"},
            {"concept": "memory usage grows", "claim": "A memory leak causes a program's memory usage to grow over time.", "weight": 0.5, "follow_up_prompt": "What happens to memory usage in a program that leaks memory?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is virtual memory?",
        "question_type": "definition",
        "prompt_text": "Explain what virtual memory is.",
        "domain": "OS",
        "rubric": [
            {"concept": "more than physical RAM", "claim": "Virtual memory lets a process use more memory than the available physical RAM.", "weight": 0.4, "follow_up_prompt": "What does virtual memory allow a process to do?"},
            {"concept": "address translation", "claim": "Virtual memory maps virtual addresses to physical addresses.", "weight": 0.3, "follow_up_prompt": "What does the operating system map in virtual memory?"},
            {"concept": "disk as extension of RAM", "claim": "Virtual memory uses disk space as an extension of RAM.", "weight": 0.3, "follow_up_prompt": "What storage does virtual memory use when RAM is full?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is a race condition?",
        "question_type": "definition",
        "prompt_text": "Explain what a race condition is in concurrent programming.",
        "domain": "OS",
        "rubric": [
            {"concept": "concurrent access to shared data", "claim": "A race condition occurs when multiple threads access shared data concurrently.", "weight": 0.4, "follow_up_prompt": "What causes a race condition between threads?"},
            {"concept": "outcome depends on timing", "claim": "The outcome of a race condition depends on the timing of thread execution.", "weight": 0.3, "follow_up_prompt": "What does the result of a race condition depend on?"},
            {"concept": "prevented by synchronization", "claim": "Race conditions can be prevented using synchronization mechanisms such as locks.", "weight": 0.3, "follow_up_prompt": "How can race conditions be prevented?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What does cache memory do?",
        "question_type": "definition",
        "prompt_text": "Explain the purpose of cache memory in a computer system.",
        "domain": "OS",
        "rubric": [
            {"concept": "stores frequently used data", "claim": "Cache memory stores frequently accessed data.", "weight": 0.4, "follow_up_prompt": "What kind of data does cache memory hold?"},
            {"concept": "faster than main memory", "claim": "Cache memory is faster than main memory.", "weight": 0.3, "follow_up_prompt": "How does the speed of cache compare to main memory?"},
            {"concept": "reduces access time", "claim": "Cache memory reduces the average time to access data.", "weight": 0.3, "follow_up_prompt": "What benefit does cache memory give to memory access time?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is a context switch?",
        "question_type": "definition",
        "prompt_text": "Explain what a context switch is.",
        "domain": "OS",
        "rubric": [
            {"concept": "save and load process state", "claim": "A context switch saves the state of the running process and loads the state of another process.", "weight": 0.5, "follow_up_prompt": "What happens to a process's state during a context switch?"},
            {"concept": "CPU sharing", "claim": "Context switching allows multiple processes to share a single CPU.", "weight": 0.5, "follow_up_prompt": "Why does an operating system perform context switches?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is a mutex?",
        "question_type": "definition",
        "prompt_text": "Explain what a mutex is and what it protects.",
        "domain": "OS",
        "rubric": [
            {"concept": "one thread at a time", "claim": "A mutex allows only one thread at a time to enter a critical section.", "weight": 0.5, "follow_up_prompt": "How many threads can hold a mutex at once?"},
            {"concept": "owner unlocks", "claim": "A mutex must be unlocked by the thread that locked it.", "weight": 0.5, "follow_up_prompt": "Which thread is responsible for releasing a mutex?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is paging?",
        "question_type": "definition",
        "prompt_text": "Explain what paging is in memory management.",
        "domain": "OS",
        "rubric": [
            {"concept": "fixed-size pages and frames", "claim": "Paging divides logical memory into fixed-size pages and physical memory into frames of the same size.", "weight": 0.5, "follow_up_prompt": "How does paging divide memory?"},
            {"concept": "no external fragmentation", "claim": "Paging eliminates external fragmentation.", "weight": 0.5, "follow_up_prompt": "What kind of fragmentation does paging avoid?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is round-robin scheduling?",
        "question_type": "definition",
        "prompt_text": "Explain how round-robin CPU scheduling works.",
        "domain": "OS",
        "rubric": [
            {"concept": "fixed time quantum", "claim": "Round-robin scheduling gives each process a fixed time quantum.", "weight": 0.5, "follow_up_prompt": "How much CPU time does each process get in round-robin?"},
            {"concept": "back of the ready queue", "claim": "In round-robin scheduling, a process whose time quantum expires moves to the back of the ready queue.", "weight": 0.5, "follow_up_prompt": "What happens to a process when its time quantum expires?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is a zombie process?",
        "question_type": "definition",
        "prompt_text": "Explain what a zombie process is.",
        "domain": "OS",
        "rubric": [
            {"concept": "finished but still in process table", "claim": "A zombie process has finished execution but still has an entry in the process table.", "weight": 0.5, "follow_up_prompt": "What state is a zombie process in?"},
            {"concept": "removed when parent reads status", "claim": "A zombie process is removed once its parent reads its exit status.", "weight": 0.5, "follow_up_prompt": "How is a zombie process cleaned up?"},
        ],
        "test_cases": None,
    },
    {
        "title": "Process vs Thread",
        "question_type": "compare",
        "prompt_text": "Compare a process and a thread.",
        "domain": "OS",
        "rubric": [
            {"concept": "separate address space", "claim": "Each process has its own separate memory address space.", "weight": 0.25, "side": "Process", "follow_up_prompt": "Do different processes share memory by default?"},
            {"concept": "process creation costly", "claim": "Creating a process is more expensive than creating a thread.", "weight": 0.25, "side": "Process", "follow_up_prompt": "How does the cost of creating a process compare to a thread?"},
            {"concept": "threads share memory", "claim": "Threads of the same process share the same memory space.", "weight": 0.25, "side": "Thread", "follow_up_prompt": "What do threads within one process share?"},
            {"concept": "thread lightweight", "claim": "A thread is lighter weight than a process.", "weight": 0.25, "side": "Thread", "follow_up_prompt": "How does the weight of a thread compare to a process?"},
        ],
        "test_cases": None,
    },
    {
        "title": "Mutex vs Semaphore",
        "question_type": "compare",
        "prompt_text": "Compare a mutex and a semaphore.",
        "domain": "OS",
        "rubric": [
            {"concept": "mutex single holder", "claim": "A mutex can be held by only one thread at a time.", "weight": 0.25, "side": "Mutex", "follow_up_prompt": "How many threads can hold a mutex at once?"},
            {"concept": "mutex owner unlocks", "claim": "A mutex is released by the thread that locked it.", "weight": 0.25, "side": "Mutex", "follow_up_prompt": "Which thread releases a mutex?"},
            {"concept": "semaphore counting", "claim": "A counting semaphore allows a fixed number of threads to access a resource at the same time.", "weight": 0.25, "side": "Semaphore", "follow_up_prompt": "How many threads can a counting semaphore admit?"},
            {"concept": "semaphore any thread signals", "claim": "A semaphore can be signaled by a different thread than the one that waited on it.", "weight": 0.25, "side": "Semaphore", "follow_up_prompt": "Can a different thread signal a semaphore than the one that waited?"},
        ],
        "test_cases": None,
    },
    {
        "title": "Stack memory vs Heap memory",
        "question_type": "compare",
        "prompt_text": "Compare stack memory and heap memory.",
        "domain": "OS",
        "rubric": [
            {"concept": "stack locals and frames", "claim": "Stack memory stores local variables and function call frames.", "weight": 0.25, "side": "Stack memory", "follow_up_prompt": "What is stored in stack memory?"},
            {"concept": "stack automatic LIFO", "claim": "Stack memory is allocated and freed automatically in last-in-first-out order.", "weight": 0.25, "side": "Stack memory", "follow_up_prompt": "How is stack memory allocated and freed?"},
            {"concept": "heap dynamic objects", "claim": "Heap memory is used for dynamically allocated objects.", "weight": 0.25, "side": "Heap memory", "follow_up_prompt": "What is stored in heap memory?"},
            {"concept": "heap managed explicitly", "claim": "Heap memory must be freed explicitly or reclaimed by a garbage collector.", "weight": 0.25, "side": "Heap memory", "follow_up_prompt": "Who frees memory on the heap?"},
        ],
        "test_cases": None,
    },
    

    # ---------------- OOP ----------------
    {
        "title": "What is method overriding?",
        "question_type": "definition",
        "prompt_text": "Explain method overriding in object-oriented programming.",
        "domain": "OOP",
        "rubric": [
            {"concept": "subclass redefines method", "claim": "Method overriding is when a subclass provides its own implementation of a method defined in its superclass.", "weight": 0.5, "follow_up_prompt": "What does a subclass do when it overrides a method?"},
            {"concept": "resolved at runtime", "claim": "The overridden method to call is chosen at runtime based on the actual type of the object.", "weight": 0.5, "follow_up_prompt": "When is the version of an overridden method chosen?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is method overloading?",
        "question_type": "definition",
        "prompt_text": "Explain method overloading in object-oriented programming.",
        "domain": "OOP",
        "rubric": [
            {"concept": "same name different parameters", "claim": "Method overloading defines multiple methods with the same name but different parameter lists.", "weight": 0.5, "follow_up_prompt": "How do overloaded methods differ from each other?"},
            {"concept": "resolved at compile time", "claim": "Overloaded methods are resolved at compile time.", "weight": 0.5, "follow_up_prompt": "When is the overloaded method to call chosen?"},
        ],
        "test_cases": None,
    },
    
    {
        "title": "What is polymorphism?",
        "question_type": "definition",
        "prompt_text": "Explain polymorphism in object-oriented programming.",
        "domain": "OOP",
        "rubric": [
            {"concept": "common interface for different classes", "claim": "Polymorphism allows objects of different classes to be treated through a common interface.", "weight": 1.0, "follow_up_prompt": "How does polymorphism let you treat different object types in a uniform way?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is encapsulation?",
        "question_type": "definition",
        "prompt_text": "Explain encapsulation in object-oriented programming.",
        "domain": "OOP",
        "rubric": [
            {"concept": "bundles data and methods", "claim": "Encapsulation bundles data and the methods that operate on it into a single unit.", "weight": 0.5, "follow_up_prompt": "What does encapsulation bundle together?"},
            {"concept": "restricts direct access", "claim": "Encapsulation restricts direct access to an object's internal state.", "weight": 0.5, "follow_up_prompt": "What does encapsulation restrict access to?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is abstraction?",
        "question_type": "definition",
        "prompt_text": "Explain abstraction in object-oriented programming.",
        "domain": "OOP",
        "rubric": [
            {"concept": "hides implementation details", "claim": "Abstraction hides implementation details and exposes only the essential features.", "weight": 0.5, "follow_up_prompt": "What does abstraction hide from the user of a class?"},
            {"concept": "abstract classes and interfaces", "claim": "Abstract classes and interfaces are used to achieve abstraction.", "weight": 0.5, "follow_up_prompt": "Which language constructs are used to achieve abstraction?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is a pure function?",
        "question_type": "definition",
        "prompt_text": "Explain what makes a function 'pure' in functional programming.",
        "domain": "OOP",
        "rubric": [
            {"concept": "deterministic output", "claim": "A pure function always returns the same output for the same input.", "weight": 0.5, "follow_up_prompt": "What does a pure function return for identical inputs?"},
            {"concept": "no side effects", "claim": "A pure function has no side effects.", "weight": 0.5, "follow_up_prompt": "Can a pure function modify external state?"},
        ],
        "test_cases": None,
    },
    {
        "title": "Abstract class vs Interface",
        "question_type": "compare",
        "prompt_text": "Compare an abstract class and an interface.",
        "domain": "OOP",
        "rubric": [
            {"concept": "abstract can have implementation", "claim": "An abstract class can contain both abstract and concrete methods.", "weight": 0.25, "side": "Abstract class", "follow_up_prompt": "Can an abstract class contain implemented methods?"},
            {"concept": "single inheritance", "claim": "A class can extend only one abstract class in languages such as Java.", "weight": 0.25, "side": "Abstract class", "follow_up_prompt": "How many abstract classes can a class extend in Java?"},
            {"concept": "interface contract", "claim": "An interface defines method signatures that implementing classes must provide.", "weight": 0.25, "side": "Interface", "follow_up_prompt": "What does an interface define?"},
            {"concept": "multiple interfaces", "claim": "A class can implement multiple interfaces.", "weight": 0.25, "side": "Interface", "follow_up_prompt": "How many interfaces can a class implement?"},
        ],
        "test_cases": None,
    },
    {
        "title": "Composition vs Inheritance",
        "question_type": "compare",
        "prompt_text": "Compare composition and inheritance as ways to reuse code.",
        "domain": "OOP",
        "rubric": [
            {"concept": "has-a", "claim": "Composition models a has-a relationship.", "weight": 0.5, "side": "Composition", "follow_up_prompt": "What relationship does composition model?"},
            {"concept": "is-a", "claim": "Inheritance models an is-a relationship.", "weight": 0.5, "side": "Inheritance", "follow_up_prompt": "What relationship does inheritance model?"},
        ],
        "test_cases": None,
    },
    {
        "title": "Class vs Object",
        "question_type": "compare",
        "prompt_text": "Compare a class and an object.",
        "domain": "OOP",
        "rubric": [
            {"concept": "class blueprint", "claim": "A class is a blueprint for creating objects.", "weight": 0.5, "side": "Class", "follow_up_prompt": "What is a class?"},
            {"concept": "object instance", "claim": "An object is an instance of a class.", "weight": 0.5, "side": "Object", "follow_up_prompt": "What is an object in relation to a class?"},
        ],
        "test_cases": None,
    },

    # ---------------- Security ----------------
    {
        "title": "How does public key infrastructure work?",
        "question_type": "definition",
        "prompt_text": "Explain the role of public and private keys in PKI.",
        "domain": "Security",
        "rubric": [
            {"concept": "public key encrypts, private key decrypts", "claim": "In public key infrastructure, the public key encrypts data and the private key decrypts it.", "weight": 1.0, "follow_up_prompt": "In PKI, which key encrypts data and which key decrypts it?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is symmetric encryption?",
        "question_type": "definition",
        "prompt_text": "Explain how symmetric encryption works.",
        "domain": "Security",
        "rubric": [
            {"concept": "same key both ways", "claim": "Symmetric encryption uses the same key for encryption and decryption.", "weight": 0.5, "follow_up_prompt": "How many keys does symmetric encryption use, and for what?"},
            {"concept": "faster than asymmetric", "claim": "Symmetric encryption is generally faster than asymmetric encryption.", "weight": 0.5, "follow_up_prompt": "How does the speed of symmetric encryption compare to asymmetric?"},
        ],
        "test_cases": None,
    },
     {
        "title": "What is a digital signature?",
        "question_type": "definition",
        "prompt_text": "Explain how a digital signature is created and verified.",
        "domain": "Security",
        "rubric": [
            {"concept": "signed with private key", "claim": "A digital signature is created using the sender's private key.", "weight": 0.4, "follow_up_prompt": "Which key creates a digital signature?"},
            {"concept": "verified with public key", "claim": "A digital signature is verified using the sender's public key.", "weight": 0.3, "follow_up_prompt": "Which key verifies a digital signature?"},
            {"concept": "detects tampering", "claim": "A valid digital signature shows that the message was not altered.", "weight": 0.3, "follow_up_prompt": "What does a valid digital signature tell the receiver about the message?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is password salting?",
        "question_type": "definition",
        "prompt_text": "Explain what salting is in password storage and why it is used.",
        "domain": "Security",
        "rubric": [
            {"concept": "random value added", "claim": "A salt is a random value added to a password before hashing.", "weight": 0.5, "follow_up_prompt": "What is a salt?"},
            {"concept": "defeats rainbow tables", "claim": "Salting prevents attackers from using precomputed rainbow tables.", "weight": 0.5, "follow_up_prompt": "What attack does salting protect against?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is a man-in-the-middle attack?",
        "question_type": "definition",
        "prompt_text": "Explain what a man-in-the-middle attack is.",
        "domain": "Security",
        "rubric": [
            {"concept": "intercepts communication", "claim": "In a man-in-the-middle attack, an attacker secretly intercepts communication between two parties.", "weight": 0.5, "follow_up_prompt": "What does the attacker do in a man-in-the-middle attack?"},
            {"concept": "TLS protects", "claim": "TLS helps protect against man-in-the-middle attacks.", "weight": 0.5, "follow_up_prompt": "Which protocol helps defend against man-in-the-middle attacks?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is SQL injection?",
        "question_type": "definition",
        "prompt_text": "Explain what SQL injection is and how to prevent it.",
        "domain": "Security",
        "rubric": [
            {"concept": "malicious SQL via input", "claim": "SQL injection inserts malicious SQL code through user input.", "weight": 0.5, "follow_up_prompt": "How does an attacker carry out SQL injection?"},
            {"concept": "parameterized queries prevent", "claim": "Parameterized queries prevent SQL injection.", "weight": 0.5, "follow_up_prompt": "What coding practice protects against SQL injection?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is a DDoS attack?",
        "question_type": "definition",
        "prompt_text": "Explain what a distributed denial-of-service attack is.",
        "domain": "Security",
        "rubric": [
            {"concept": "overwhelms with traffic from many sources", "claim": "A DDoS attack overwhelms a target with traffic from many sources.", "weight": 0.5, "follow_up_prompt": "Where does the traffic in a DDoS attack come from?"},
            {"concept": "makes service unavailable", "claim": "The goal of a DDoS attack is to make a service unavailable to legitimate users.", "weight": 0.5, "follow_up_prompt": "What is the goal of a DDoS attack?"},
        ],
        "test_cases": None,
    },
    {
        "title": "Symmetric vs Public-key encryption",
        "question_type": "compare",
        "prompt_text": "Compare symmetric encryption and public-key encryption.",
        "domain": "Security",
        "rubric": [
            {"concept": "single shared key", "claim": "Symmetric encryption uses a single shared key.", "weight": 0.25, "side": "Symmetric", "follow_up_prompt": "How many keys does symmetric encryption use?"},
            {"concept": "faster", "claim": "Symmetric encryption is faster than public-key encryption.", "weight": 0.25, "side": "Symmetric", "follow_up_prompt": "How does symmetric encryption's speed compare?"},
            {"concept": "key pair", "claim": "Public-key encryption uses a pair of public and private keys.", "weight": 0.25, "side": "Public-key", "follow_up_prompt": "What keys does public-key encryption use?"},
            {"concept": "no shared secret", "claim": "Public-key encryption does not require sharing a secret key in advance.", "weight": 0.25, "side": "Public-key", "follow_up_prompt": "Does public-key encryption need a pre-shared secret?"},
        ],
        "test_cases": None,
    },
    {
        "title": "Encryption vs Hashing",
        "question_type": "compare",
        "prompt_text": "Compare encryption and hashing.",
        "domain": "Security",
        "rubric": [
            {"concept": "reversible with key", "claim": "Encryption can be reversed with the correct key.", "weight": 0.5, "side": "Encryption", "follow_up_prompt": "Can encrypted data be recovered?"},
            {"concept": "one-way", "claim": "Hashing is a one-way function that cannot feasibly be reversed.", "weight": 0.5, "side": "Hashing", "follow_up_prompt": "Can hashed data be recovered?"},
        ],
        "test_cases": None,
    },
    # ---------------- Software Engineering ----------------
    {
        "title": "What does Git enable for collaboration?",
        "question_type": "definition",
        "prompt_text": "Explain how Git supports collaboration between multiple developers.",
        "domain": "Software Engineering",
        "rubric": [
            {"concept": "tracks changes over time", "claim": "Git tracks changes to files over time.", "weight": 0.4, "follow_up_prompt": "What does Git record about a project?"},
            {"concept": "branching for parallel work", "claim": "Branching in Git lets developers work on separate lines of development.", "weight": 0.3, "follow_up_prompt": "How do branches help developers work in parallel?"},
            {"concept": "merging combines changes", "claim": "Merging in Git combines changes from different branches.", "weight": 0.3, "follow_up_prompt": "How are changes from different branches brought together?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What do unit tests verify?",
        "question_type": "definition",
        "prompt_text": "Explain what unit tests are meant to verify.",
        "domain": "Software Engineering",
        "rubric": [
            {"concept": "individual components in isolation", "claim": "Unit tests verify that individual components of code work correctly in isolation.", "weight": 0.5, "follow_up_prompt": "What scope of code does a unit test typically check?"},
            {"concept": "mocks isolate dependencies", "claim": "Mocks or stubs are used in unit tests to isolate the unit from its dependencies.", "weight": 0.5, "follow_up_prompt": "How do unit tests isolate the code under test from its dependencies?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is Agile?",
        "question_type": "definition",
        "prompt_text": "Explain the Agile approach to software development.",
        "domain": "Software Engineering",
        "rubric": [
            {"concept": "short iterations", "claim": "Agile develops software in short iterations.", "weight": 0.5, "follow_up_prompt": "How long are the development cycles in Agile?"},
            {"concept": "collaboration and change", "claim": "Agile emphasizes customer collaboration and responding to change.", "weight": 0.5, "follow_up_prompt": "What does Agile value in its relationship with customers?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is continuous integration?",
        "question_type": "definition",
        "prompt_text": "Explain what continuous integration is.",
        "domain": "Software Engineering",
        "rubric": [
            {"concept": "frequent merges to shared repo", "claim": "In continuous integration, developers frequently merge code changes into a shared repository.", "weight": 0.5, "follow_up_prompt": "How often do developers merge their changes in continuous integration?"},
            {"concept": "automated build and test", "claim": "In continuous integration, each merge triggers an automated build and tests.", "weight": 0.5, "follow_up_prompt": "What happens automatically after a change is merged in CI?"},
        ],
        "test_cases": None,
    },
    {
        
        "title": "What is refactoring?",
        "question_type": "definition",
        "prompt_text": "Explain what refactoring is.",
        "domain": "Software Engineering",
        "rubric": [
            {"concept": "no behavior change", "claim": "Refactoring restructures existing code without changing its external behavior.", "weight": 0.5, "follow_up_prompt": "What stays the same when you refactor code?"},
            {"concept": "improves maintainability", "claim": "Refactoring improves the readability or maintainability of code.", "weight": 0.5, "follow_up_prompt": "Why do developers refactor code?"},
        ],
        "test_cases": None,
    },
    {
        "title": "Monolith vs Microservices",
        "question_type": "compare",
        "prompt_text": "Compare a monolithic architecture with a microservices architecture.",
        "domain": "Software Engineering",
        "rubric": [
            {"concept": "independently deployable", "claim": "A microservices architecture structures an application as a collection of independently deployable services.", "weight": 0.25, "side": "Microservices", "follow_up_prompt": "What does independently deployable mean in microservices?"},
            {"concept": "service owns data", "claim": "Each microservice typically owns its own data store.", "weight": 0.25, "side": "Microservices", "follow_up_prompt": "Which data store does a microservice typically use?"},
            {"concept": "single deployable unit", "claim": "A monolithic architecture bundles all application functionality into a single deployable unit.", "weight": 0.25, "side": "Monolith", "follow_up_prompt": "How is a monolithic application deployed?"},
            {"concept": "scaled as a whole", "claim": "A monolithic application is scaled as a whole.", "weight": 0.25, "side": "Monolith", "follow_up_prompt": "How is a monolith scaled?"},
        ],
        "test_cases": None,
    },
    {
        "title": "Waterfall vs Agile",
        "question_type": "compare",
        "prompt_text": "Compare the Waterfall and Agile development models.",
        "domain": "Software Engineering",
        "rubric": [
            {"concept": "sequential phases", "claim": "Waterfall follows sequential phases where each phase finishes before the next begins.", "weight": 0.5, "side": "Waterfall", "follow_up_prompt": "How are the phases organized in Waterfall?"},
            {"concept": "iterative cycles", "claim": "Agile develops software in short iterative cycles.", "weight": 0.5, "side": "Agile", "follow_up_prompt": "How is development organized in Agile?"},
        ],
        "test_cases": None,
    },
    {
        "title": "Git merge vs Git rebase",
        "question_type": "compare",
        "prompt_text": "Compare git merge and git rebase.",
        "domain": "Software Engineering",
        "rubric": [
            {"concept": "merge commit", "claim": "Git merge combines branches by creating a merge commit that preserves history.", "weight": 0.5, "side": "Merge", "follow_up_prompt": "What does git merge create?"},
            {"concept": "linear history", "claim": "Git rebase rewrites commits to produce a linear history.", "weight": 0.5, "side": "Rebase", "follow_up_prompt": "What does git rebase do to the commit history?"},
        ],
        "test_cases": None,
    },

    # ---------------- Coding questions ----------------
    {
        "title": "Sum two numbers",
        "question_type": "coding",
        "prompt_text": "Read two integers from input, separated by a space, and print their sum.",
        "domain": "DSA",
        "rubric": None,
        "test_cases": [
            {"input": "2 3", "expected_output": "5"},
            {"input": "10 20", "expected_output": "30"},
            {"input": "-5 5", "expected_output": "0"},
            {"input": "100 200", "expected_output": "300"},
        ],
    }, 
    {
        "title": "Two Odd Occurring",
        "question_type": "coding",
        "prompt_text": (
            "Given an unsorted array arr of positive integers, every "
            "number occurs an even number of times except for exactly "
            "two numbers that occur an odd number of times. Find those "
            "two numbers and print them in decreasing order.\n\n"
            "Input format:\n"
            "The first line contains an integer n, the number of elements.\n"
            "The second line contains n space-separated positive integers.\n\n"
            "Output format:\n"
            "Print the two numbers in decreasing order, separated by a space."
        ),
        "domain": "DSA",
        "rubric": None,
        "test_cases": [
            {
                "input": "8\n4 2 4 5 2 3 3 1",
                "expected_output": "5 1"
            },
            {
                "input": "8\n1 7 5 7 5 4 7 4",
                "expected_output": "7 1"
            },
            {
                "input": "2\n10 20",
                "expected_output": "20 10"
            },
            {
                "input": "6\n1 1 2 2 3 4",
                "expected_output": "4 3"
            },
            {
                "input": "10\n5 5 8 8 9 9 12 12 15 20",
                "expected_output": "20 15"
            },
            {
                "input": "8\n10000000 2 10000000 3 2 4 4 5",
                "expected_output": "5 3"
            }
        ],
    },
    {
        "title": "Infix to Postfix",
        "question_type": "coding",
        "prompt_text": (
            "You are given a string s representing an infix expression. "
            "Convert the infix expression into postfix notation.\n\n"
            "Operator precedence and associativity:\n"
            "^ has the highest precedence and is right-associative.\n"
            "* and / have the next highest precedence and are "
            "left-associative.\n"
            "+ and - have the lowest precedence and are left-associative.\n\n"
            "The expression may contain operands (a-z, A-Z, 0-9), "
            "operators (+, -, *, /, ^), and parentheses.\n\n"
            "Input format:\n"
            "The input contains a single infix expression string.\n\n"
            "Output format:\n"
            "Print the corresponding postfix expression without spaces."
        ),
        "domain": "DSA",
        "rubric": None,
        "test_cases": [
            {
                "input": "a*(b+c)/d",
                "expected_output": "abc+*d/"
            },
            {
                "input": "a+b*c+d",
                "expected_output": "abc*+d+"
            },
            {
                "input": "(a+b)*(c+d)",
                "expected_output": "ab+cd+*"
            },
            {
                "input": "a+b",
                "expected_output": "ab+"
            },
            {
                "input": "a^b^c",
                "expected_output": "abc^^"
            },
            {
                "input": "a-b-c",
                "expected_output": "ab-c-"
            },
            {
                "input": "a+b*(c^d-e)^(f+g*h)-i",
                "expected_output": "abcd^e-fgh*+^*+i-"
            },
            {
                "input": "A1+B2*C3",
                "expected_output": "A1B2C3*+"
            }
        ],
    },

    {
        "title": "Armstrong Numbers",
        "question_type": "coding",
        "prompt_text": "You are given a 3-digit number n, Find whether it is an Armstrong number or not.",
        "domain": "DSA",
        "rubric": None,
        "test_cases": [
            {"input": "153", "expected_output": "true"},
            {"input": "372", "expected_output": "false"},
            {"input": "100", "expected_output": "false"},
        ],
    }, 
    {
        "title": "Fractional Knapsack",
        "question_type": "coding",
        "prompt_text": (
            "Given two arrays, val and wt, representing the values and "
            "weights of items, and an integer capacity representing the "
            "maximum weight the knapsack can hold, determine the maximum "
            "total value that can be achieved. You are allowed to take "
            "fractions of items if necessary.\n\n"
            "Input format:\n"
            "The first line contains an integer n, the number of items.\n"
            "The second line contains n space-separated integers "
            "representing val.\n"
            "The third line contains n space-separated integers "
            "representing wt.\n"
            "The fourth line contains an integer capacity.\n\n"
            "Output format:\n"
            "Print the maximum total value rounded to 5 decimal places."
        ),
        "domain": "DSA",
        "rubric": None,
        "test_cases": [
            {
                "input": "3\n60 100 120\n10 20 30\n50",
                "expected_output": "240.00000"
            },
            {
                "input": "1\n500\n30\n10",
                "expected_output": "166.66667"
            },
            {
                "input": "3\n10 20 30\n5 10 15\n15",
                "expected_output": "30.00000"
            },
            {
                "input": "4\n10 40 30 50\n5 4 6 3\n10",
                "expected_output": "100.00000"
            }
        ],
    },
    
    {
        "title": "Median in Stream",
        "question_type": "coding",
        "prompt_text": (
            "Given an array arr representing a stream of integers read "
            "sequentially, find the median after each new integer is read.\n\n"
            "If the number of elements encountered so far is odd, the "
            "median is the middle element after sorting. If it is even, "
            "the median is the average of the two middle elements.\n\n"
            "Input format:\n"
            "The first line contains an integer n, the number of elements.\n"
            "The second line contains n space-separated integers.\n\n"
            "Output format:\n"
            "Print the median after each insertion, separated by spaces. "
            "Print each median with one decimal place."
        ),
        "domain": "DSA",
        "rubric": None,
        "test_cases": [
            {
                "input": "6\n5 15 1 3 2 8",
                "expected_output": "5.0 10.0 5.0 4.0 3.0 4.0"
            },
            {
                "input": "4\n2 2 2 2",
                "expected_output": "2.0 2.0 2.0 2.0"
            },
            {
                "input": "1\n7",
                "expected_output": "7.0"
            },
            {
                "input": "5\n1 2 3 4 5",
                "expected_output": "1.0 1.5 2.0 2.5 3.0"
            },
            {
                "input": "5\n10 5 8 1 3",
                "expected_output": "10.0 7.5 8.0 6.5 5.0"
            },
            {
                "input": "4\n-5 -1 -3 -2",
                "expected_output": "-5.0 -3.0 -3.0 -2.5"
            }
        ],
    },
    
    {
        "title": "Check if Array is Max Heap",
        "question_type": "coding",
        "prompt_text": (
            "Given an array arr representing the level-order traversal "
            "of a binary tree, determine whether it satisfies the max-heap "
            "property. In a max heap, every parent node must be greater "
            "than or equal to its children.\n\n"
            "Input format:\n"
            "The first line contains an integer n, the number of elements.\n"
            "The second line contains n space-separated integers.\n\n"
            "Output format:\n"
            "Print 'true' if the array represents a valid max heap; "
            "otherwise, print 'false'."
        ),
        "domain": "DSA",
        "rubric": None,
        "test_cases": [
            {
                "input": "6\n90 15 10 7 12 2",
                "expected_output": "true"
            },
            {
                "input": "6\n9 15 10 7 12 11",
                "expected_output": "false"
            },
            {
                "input": "1\n5",
                "expected_output": "true"
            },
            {
                "input": "5\n100 50 90 20 30",
                "expected_output": "true"
            },
            {
                "input": "5\n100 50 90 60 30",
                "expected_output": "false"
            },
            {
                "input": "6\n10 10 10 10 10 10",
                "expected_output": "true"
            }
        ],
    },


    {
        "title": "Check if a number is prime",
        "question_type": "coding",
        "prompt_text": "Read an integer n. Print 'Yes' if it is prime, otherwise print 'No'.",
        "domain": "DSA",
        "rubric": None,
        "test_cases": [
            {"input": "7", "expected_output": "Yes"},
            {"input": "10", "expected_output": "No"},
            {"input": "2", "expected_output": "Yes"},
            {"input": "1", "expected_output": "No"},
        ],
    },
    {
        "title": "Reverse a string",
        "question_type": "coding",
        "prompt_text": "Read a string and print it reversed.",
        "domain": "DSA",
        "rubric": None,
        "test_cases": [
            {"input": "hello", "expected_output": "olleh"},
            {"input": "abcd", "expected_output": "dcba"},
            {"input": "a", "expected_output": "a"},
        ],
    },
    
    {
        "title": "Reaching End with Jumps",
        "question_type": "coding",
        "prompt_text": (
            "Given an array of non-negative integers arr, where each "
            "element denotes the maximum length of a jump you can make "
            "from that position, determine whether you can reach the "
            "last index starting from the first index.\n\n"
            "Input format:\n"
            "The first line contains an integer n, the number of elements.\n"
            "The second line contains n space-separated integers "
            "representing arr.\n\n"
            "Output format:\n"
            "Print 'true' if the last index is reachable; otherwise, "
            "print 'false'."
        ),
        "domain": "DSA",
        "rubric": None,
        "test_cases": [
            {
                "input": "6\n1 2 0 3 0 0",
                "expected_output": "true"
            },
            {
                "input": "3\n1 0 2",
                "expected_output": "false"
            },
            {
                "input": "1\n0",
                "expected_output": "true"
            },
            {
                "input": "5\n2 0 2 0 1",
                "expected_output": "true"
            },
            {
                "input": "4\n0 1 2 3",
                "expected_output": "false"
            },
            {
                "input": "5\n3 2 1 0 4",
                "expected_output": "false"
            }
        ],
    },

    {
        "title": "Find the maximum of three numbers",
        "question_type": "coding",
        "prompt_text": "Read three integers separated by spaces and print the maximum.",
        "domain": "DSA",
        "rubric": None,
        "test_cases": [
            {"input": "3 7 5", "expected_output": "7"},
            {"input": "-1 -5 -3", "expected_output": "-1"},
            {"input": "10 10 10", "expected_output": "10"},
        ],
    },
    {
        "title": "K Largest Elements",
        "question_type": "coding",
        "prompt_text": (
            "Given an array arr of positive integers and an integer k, "
            "find the k largest elements in the array and print them "
            "in decreasing order.\n\n"
            "Input format:\n"
            "The first line contains an integer n, the number of elements.\n"
            "The second line contains n space-separated positive integers.\n"
            "The third line contains an integer k.\n\n"
            "Output format:\n"
            "Print the k largest elements in decreasing order, "
            "separated by spaces."
        ),
        "domain": "DSA",
        "rubric": None,
        "test_cases": [
            {
                "input": "5\n12 5 787 1 23\n2",
                "expected_output": "787 23"
            },
            {
                "input": "7\n1 23 12 9 30 2 50\n3",
                "expected_output": "50 30 23"
            },
            {
                "input": "2\n12 23\n1",
                "expected_output": "23"
            },
            {
                "input": "5\n4 1 7 3 9\n5",
                "expected_output": "9 7 4 3 1"
            },
            {
                "input": "4\n1000000 5 999999 10\n2",
                "expected_output": "1000000 999999"
            },
            {
                "input": "6\n5 5 2 8 8 1\n3",
                "expected_output": "8 8 5"
            }
        ],
    },

    {
        "title": "Compute factorial",
        "question_type": "coding",
        "prompt_text": "Read an integer n and print n! (n factorial).",
        "domain": "DSA",
        "rubric": None,
        "test_cases": [
            {"input": "5", "expected_output": "120"},
            {"input": "0", "expected_output": "1"},
            {"input": "1", "expected_output": "1"},
            {"input": "6", "expected_output": "720"},
        ],
    },
    {
        "title": "Check if a string is a palindrome",
        "question_type": "coding",
        "prompt_text": "Read a string and print 'Yes' if it is a palindrome, otherwise print 'No'.",
        "domain": "DSA",
        "rubric": None,
        "test_cases": [
            {"input": "madam", "expected_output": "Yes"},
            {"input": "hello", "expected_output": "No"},
            {"input": "a", "expected_output": "Yes"},
            {"input": "racecar", "expected_output": "Yes"},
        ],
    },
    {
        "title": "Find the GCD of two numbers",
        "question_type": "coding",
        "prompt_text": "Read two integers separated by a space and print their greatest common divisor.",
        "domain": "DSA",
        "rubric": None,
        "test_cases": [
            {"input": "12 18", "expected_output": "6"},
            {"input": "7 13", "expected_output": "1"},
            {"input": "100 75", "expected_output": "25"},
        ],
    },
    
    {
        "title": "Bit Difference",
        "question_type": "coding",
        "prompt_text": (
            "You are given two integers a and b. Count the number "
            "of bits that need to be flipped to convert a into b. "
            "Flipping a bit means changing 0 to 1 or 1 to 0.\n\n"
            "Input format:\n"
            "The first line contains two space-separated integers a and b.\n\n"
            "Output format:\n"
            "Print the number of bits that need to be flipped."
        ),
        "domain": "DSA",
        "rubric": None,
        "test_cases": [
            {
                "input": "10 20",
                "expected_output": "4"
            },
            {
                "input": "20 25",
                "expected_output": "3"
            },
            {
                "input": "7 7",
                "expected_output": "0"
            },
            {
                "input": "1 2",
                "expected_output": "2"
            },
            {
                "input": "8 15",
                "expected_output": "3"
            },
            {
                "input": "1000000 1",
                "expected_output": "7"
            }
        ],
    },

    {
        "title": "Count vowels in a string",
        "question_type": "coding",
        "prompt_text": "Read a string and print the number of vowels (a, e, i, o, u) it contains.",
        "domain": "DSA",
        "rubric": None,
        "test_cases": [
            {"input": "hello", "expected_output": "2"},
            {"input": "sky", "expected_output": "0"},
            {"input": "aeiou", "expected_output": "5"},
        ],
    },
    {
        "title": "Nth Fibonacci number",
        "question_type": "coding",
        "prompt_text": "Read an integer n and print the nth Fibonacci number (0-indexed, F(0)=0, F(1)=1).",
        "domain": "DSA",
        "rubric": None,
        "test_cases": [
            {"input": "0", "expected_output": "0"},
            {"input": "1", "expected_output": "1"},
            {"input": "10", "expected_output": "55"},
            {"input": "5", "expected_output": "5"},
        ],
    },
    {
        "title": "Count Set Bits in 1 to n",
        "question_type": "coding",
        "prompt_text": (
            "Given an integer n, return the total number of set bits "
            "in the binary representations of all integers from 1 to n, "
            "both inclusive.\n\n"
            "Input format:\n"
            "The input contains a single integer n.\n\n"
            "Output format:\n"
            "Print the total number of set bits."
        ),
        "domain": "DSA",
        "rubric": None,
        "test_cases": [
            {
                "input": "4",
                "expected_output": "5"
            },
            {
                "input": "17",
                "expected_output": "35"
            },
            {
                "input": "1",
                "expected_output": "1"
            },
            {
                "input": "8",
                "expected_output": "13"
            },
            {
                "input": "100",
                "expected_output": "319"
            },
            {
                "input": "100000000",
                "expected_output": "1314447104"
            }
        ],
    },
        
    {
        "title": "Sieve of Eratosthenes",
        "question_type": "coding",
        "prompt_text": (
            "Given a positive integer n, find all prime numbers less "
            "than or equal to n using the Sieve of Eratosthenes algorithm.\n\n"
            "Input format:\n"
            "The input contains a single integer n.\n\n"
            "Output format:\n"
            "Print all prime numbers less than or equal to n in "
            "ascending order, separated by spaces."
        ),
        "domain": "DSA",
        "rubric": None,
        "test_cases": [
            {
                "input": "10",
                "expected_output": "2 3 5 7"
            },
            {
                "input": "35",
                "expected_output": "2 3 5 7 11 13 17 19 23 29 31"
            },
            {
                "input": "2",
                "expected_output": "2"
            },
            {
                "input": "1",
                "expected_output": ""
            },
            {
                "input": "20",
                "expected_output": "2 3 5 7 11 13 17 19"
            },
            {
                "input": "100",
                "expected_output": (
                    "2 3 5 7 11 13 17 19 23 29 31 37 41 43 47 "
                    "53 59 61 67 71 73 79 83 89 97"
                )
            }
        ],
    },
    
    {
        "title": "Trapping Rain Water",
        "question_type": "coding",
        "prompt_text": (
            "Given an array arr of non-negative integers representing "
            "the heights of blocks, where each block has width 1, "
            "calculate the total amount of rainwater that can be "
            "trapped between the blocks.\n\n"
            "Input format:\n"
            "The first line contains an integer n, the number of blocks.\n"
            "The second line contains n space-separated integers "
            "representing the block heights.\n\n"
            "Output format:\n"
            "Print the total amount of trapped rainwater in units."
        ),
        "domain": "DSA",
        "rubric": None,
        "test_cases": [
            {
                "input": "7\n3 0 1 0 4 0 2",
                "expected_output": "10"
            },
            {
                "input": "5\n3 0 2 0 4",
                "expected_output": "7"
            },
            {
                "input": "4\n1 2 3 4",
                "expected_output": "0"
            },
            {
                "input": "7\n2 1 5 3 1 0 4",
                "expected_output": "9"
            },
            {
                "input": "5\n5 5 5 5 5",
                "expected_output": "0"
            },
            {
                "input": "5\n4 0 0 0 4",
                "expected_output": "12"
            },
            {
                "input": "1\n0",
                "expected_output": "0"
            }
        ],
    },]


def seed():
    db = SessionLocal()
    try:
        added = 0
        updated = 0

        for q in QUESTIONS:
            # Match an existing question by title
            matches = (
                db.query(Question)
                .filter(Question.title == q["title"])
                .order_by(Question.id)
                .all()
            )

            if matches:
                question = matches[0]  # update the oldest one, keep its id
                question.question_type = q["question_type"]
                question.prompt_text = q["prompt_text"]
                question.domain = q["domain"]
                question.rubric = q["rubric"]
                question.test_cases = q["test_cases"]
                updated += 1

                if len(matches) > 1:
                    print(
                        f"Warning: {len(matches)} rows share the title "
                        f"'{q['title']}'. Updated id={question.id}; "
                        f"ids {[m.id for m in matches[1:]]} are leftover duplicates."
                    )
            else:
                db.add(Question(
                    title=q["title"],
                    question_type=q["question_type"],
                    prompt_text=q["prompt_text"],
                    domain=q["domain"],
                    rubric=q["rubric"],
                    test_cases=q["test_cases"],
                ))
                added += 1

        db.commit()
        print(f"Done. Added {added} new, updated {updated} existing.")

        # Print a summary by domain and type
        from collections import Counter
        domain_counts = Counter(q["domain"] for q in QUESTIONS)
        type_counts = Counter(q["question_type"] for q in QUESTIONS)
        print(f"By domain: {dict(domain_counts)}")
        print(f"By type: {dict(type_counts)}")

    finally:
        db.close()


if __name__ == "__main__":
    seed()
