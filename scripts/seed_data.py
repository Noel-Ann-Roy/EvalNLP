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
            {"concept": "stack is LIFO", "claim": "A stack follows Last-In-First-Out order, where the most recently added element is removed first.", "weight": 0.5, "side": "Stack", "follow_up_prompt": "In what order does a stack remove elements?"},
            {"concept": "queue is FIFO", "claim": "A queue follows First-In-First-Out order, removing the oldest element first.", "weight": 0.5, "side": "Queue", "follow_up_prompt": "In what order does a queue remove elements?"},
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
            {"concept": "reliable ordered delivery", "claim": "TCP guarantees reliable, ordered delivery of data between two hosts.", "weight": 1.0, "follow_up_prompt": "What does TCP guarantee about how data arrives at its destination?"},
        ],
        "test_cases": None,
    },
    {
        "title": "TCP vs UDP",
        "question_type": "compare",
        "prompt_text": "Compare TCP and UDP in terms of reliability and connection model.",
        "domain": "Networking",
        "rubric": [
            {"concept": "TCP reliability", "claim": "TCP guarantees reliable, ordered delivery of data.", "weight": 0.5, "side": "TCP", "follow_up_prompt": "What does TCP guarantee about data delivery?"},
            {"concept": "UDP speed/no guarantee", "claim": "UDP is a fast, connectionless protocol with no delivery guarantees.", "weight": 0.5, "side": "UDP", "follow_up_prompt": "What kind of guarantees does UDP provide about delivery?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is HTTP statelessness?",
        "question_type": "definition",
        "prompt_text": "Explain what it means for HTTP to be a stateless protocol.",
        "domain": "Networking",
        "rubric": [
            {"concept": "no memory of previous requests", "claim": "HTTP is a stateless protocol, meaning each request is processed independently without memory of previous requests.", "weight": 1.0, "follow_up_prompt": "Does an HTTP server remember previous requests by default? Why or why not?"},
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
        "title": "What does load balancing do?",
        "question_type": "definition",
        "prompt_text": "Explain the purpose of load balancing in a networked system.",
        "domain": "Networking",
        "rubric": [
            {"concept": "distributes traffic to prevent overload", "claim": "Load balancing distributes incoming network traffic across multiple servers to prevent any single server from being overwhelmed.", "weight": 1.0, "follow_up_prompt": "What problem does load balancing solve for a group of servers?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What HTTP methods does REST use?",
        "question_type": "definition",
        "prompt_text": "Explain how REST APIs use standard HTTP methods.",
        "domain": "Networking",
        "rubric": [
            {"concept": "GET/POST/PUT/DELETE map to operations", "claim": "REST APIs use standard HTTP methods like GET, POST, PUT, and DELETE to perform operations on resources.", "weight": 1.0, "follow_up_prompt": "Which HTTP methods does a REST API typically use, and what does each represent?"},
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
            {"concept": "ACID definition", "claim": "A database transaction must satisfy ACID properties: atomicity, consistency, isolation, and durability.", "weight": 1.0, "follow_up_prompt": "What do the four letters in ACID stand for, and why does a transaction need all of them?"},
        ],
        "test_cases": None,
    },
    {
        "title": "Normalization vs Denormalization",
        "question_type": "compare",
        "prompt_text": "Compare normalization and denormalization in relational databases.",
        "domain": "DBMS",
        "rubric": [
            {"concept": "normalization reduces redundancy", "claim": "Normalization reduces data redundancy by organizing data into related tables.", "weight": 0.5, "side": "Normalization", "follow_up_prompt": "What problem does normalization solve in a relational database?"},
            {"concept": "denormalization improves read speed", "claim": "Denormalization intentionally introduces redundancy to improve read performance.", "weight": 0.5, "side": "Denormalization", "follow_up_prompt": "Why might a database intentionally introduce redundancy through denormalization?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What does indexing trade off?",
        "question_type": "definition",
        "prompt_text": "Explain the trade-off involved in adding an index to a database column.",
        "domain": "DBMS",
        "rubric": [
            {"concept": "read speedup vs write/storage cost", "claim": "Indexing a database column speeds up read queries at the cost of slower writes and extra storage.", "weight": 1.0, "follow_up_prompt": "What do you gain and what do you give up when you add an index to a column?"},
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
            {"concept": "circular wait on held resources", "claim": "In an operating system, a deadlock occurs when processes wait indefinitely for resources held by each other.", "weight": 1.0, "follow_up_prompt": "What condition between processes leads to a deadlock?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What does garbage collection do?",
        "question_type": "definition",
        "prompt_text": "Explain what garbage collection does in memory management.",
        "domain": "OS",
        "rubric": [
            {"concept": "reclaims unreachable memory", "claim": "Garbage collection automatically reclaims memory that is no longer reachable by a running program.", "weight": 1.0, "follow_up_prompt": "What kind of memory does garbage collection clean up?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is a race condition?",
        "question_type": "definition",
        "prompt_text": "Explain what a race condition is in concurrent programming.",
        "domain": "OS",
        "rubric": [
            {"concept": "unsynchronized concurrent access to shared data", "claim": "A race condition occurs when multiple threads access shared data concurrently without proper synchronization.", "weight": 1.0, "follow_up_prompt": "What causes a race condition between threads?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What does cache memory do?",
        "question_type": "definition",
        "prompt_text": "Explain the purpose of cache memory in a computer system.",
        "domain": "OS",
        "rubric": [
            {"concept": "stores hot data near CPU to cut latency", "claim": "Cache memory stores frequently accessed data close to the CPU to reduce memory access latency.", "weight": 1.0, "follow_up_prompt": "Why does storing frequently used data in cache memory speed things up?"},
        ],
        "test_cases": None,
    },

    # ---------------- OOP ----------------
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
            {"concept": "restricts direct access to internal state", "claim": "In object-oriented programming, encapsulation restricts direct access to an object's internal state.", "weight": 1.0, "follow_up_prompt": "What does encapsulation protect, and how?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What is a pure function?",
        "question_type": "definition",
        "prompt_text": "Explain what makes a function 'pure' in functional programming.",
        "domain": "OOP",
        "rubric": [
            {"concept": "deterministic output, no side effects", "claim": "A pure function always produces the same output for the same input and has no side effects.", "weight": 1.0, "follow_up_prompt": "What two properties make a function 'pure'?"},
        ],
        "test_cases": None,
    },

    # ---------------- Security ----------------
    {
        "title": "What is symmetric encryption?",
        "question_type": "definition",
        "prompt_text": "Explain how symmetric encryption works.",
        "domain": "Security",
        "rubric": [
            {"concept": "same key for encrypt and decrypt", "claim": "Symmetric encryption uses the same key for both encryption and decryption of data.", "weight": 1.0, "follow_up_prompt": "How many keys does symmetric encryption use, and for what?"},
        ],
        "test_cases": None,
    },
    {
        "title": "How does public key infrastructure work?",
        "question_type": "definition",
        "prompt_text": "Explain the role of public and private keys in PKI.",
        "domain": "Security",
        "rubric": [
            {"concept": "public key encrypts, private key decrypts", "claim": "Public key infrastructure uses a pair of keys, where the public key encrypts data and the private key decrypts it.", "weight": 1.0, "follow_up_prompt": "In PKI, which key encrypts data and which key decrypts it?"},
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
            {"concept": "tracks history, supports branching/merging", "claim": "Git tracks changes to files over time and allows multiple developers to collaborate through branching and merging.", "weight": 1.0, "follow_up_prompt": "How does Git let multiple developers work on the same project at once?"},
        ],
        "test_cases": None,
    },
    {
        "title": "What do unit tests verify?",
        "question_type": "definition",
        "prompt_text": "Explain what unit tests are meant to verify.",
        "domain": "Software Engineering",
        "rubric": [
            {"concept": "individual components in isolation", "claim": "Unit tests verify that individual components of code work correctly in isolation.", "weight": 1.0, "follow_up_prompt": "What scope of code does a unit test typically check?"},
        ],
        "test_cases": None,
    },
    {
        "title": "Monolith vs Microservices",
        "question_type": "compare",
        "prompt_text": "Compare a monolithic architecture with a microservices architecture.",
        "domain": "Software Engineering",
        "rubric": [
            {"concept": "microservices are independently deployable", "claim": "A microservices architecture structures an application as a collection of independently deployable services.", "weight": 0.5, "side": "Microservices", "follow_up_prompt": "What does 'independently deployable' mean in a microservices architecture?"},
            {"concept": "monolith is a single deployable unit", "claim": "A monolithic architecture bundles all application functionality into a single deployable unit.", "weight": 0.5, "side": "Monolith", "follow_up_prompt": "How is a monolithic architecture deployed, compared to microservices?"},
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
]


def seed():
    db = SessionLocal()
    try:
        existing_count = db.query(Question).count()
        if existing_count > 0:
            print(f"Database already has {existing_count} questions.")
            confirm = input("Add seed questions anyway? This may create duplicates. (y/n): ")
            if confirm.lower() != "y":
                print("Aborted.")
                return

        for q in QUESTIONS:
            question = Question(
                title=q["title"],
                question_type=q["question_type"],
                prompt_text=q["prompt_text"],
                domain=q["domain"],
                rubric=q["rubric"],
                test_cases=q["test_cases"],
            )
            db.add(question)

        db.commit()
        print(f"Seeded {len(QUESTIONS)} questions successfully.")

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