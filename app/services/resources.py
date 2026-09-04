"""
Curated learning resources by domain, used to build the personalized roadmap.
Hand-picked, not generated - keeps roadmap output deterministic and explainable,
consistent with the project's template-based (not LLM-generated) feedback design.
"""

DOMAIN_RESOURCES = {
    "DSA": [
        {"title": "GeeksforGeeks - Data Structures", "url": "https://www.geeksforgeeks.org/data-structures/", "type": "article"},
        {"title": "MIT 6.006 Introduction to Algorithms (OCW)", "url": "https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/", "type": "course"},
        {"title": "VisuAlgo - Data Structure Visualizations", "url": "https://visualgo.net/en", "type": "interactive"},
    ],
    "Networking": [
        {"title": "GeeksforGeeks - Computer Networks", "url": "https://www.geeksforgeeks.org/computer-network-tutorials/", "type": "article"},
        {"title": "Computer Networking: A Top-Down Approach (Kurose & Ross) - course notes", "url": "https://gaia.cs.umass.edu/kurose_ross/index.php", "type": "textbook"},
        {"title": "Cloudflare Learning Center - Networking Fundamentals", "url": "https://www.cloudflare.com/learning/", "type": "article"},
    ],
    "DBMS": [
        {"title": "GeeksforGeeks - DBMS", "url": "https://www.geeksforgeeks.org/dbms/", "type": "article"},
        {"title": "CMU 15-445 Intro to Database Systems (free lectures)", "url": "https://15445.courses.cs.cmu.edu/", "type": "course"},
        {"title": "Use The Index, Luke - SQL Indexing Guide", "url": "https://use-the-index-luke.com/", "type": "article"},
    ],
    "OS": [
        {"title": "GeeksforGeeks - Operating Systems", "url": "https://www.geeksforgeeks.org/operating-systems/", "type": "article"},
        {"title": "Operating Systems: Three Easy Pieces (free textbook)", "url": "https://pages.cs.wisc.edu/~remzi/OSTEP/", "type": "textbook"},
        {"title": "Berkeley CS162 Operating Systems (OCW-style lectures)", "url": "https://cs162.org/", "type": "course"},
    ],
    "OOP": [
        {"title": "GeeksforGeeks - OOP Concepts", "url": "https://www.geeksforgeeks.org/object-oriented-programming-oops-concept-in-java/", "type": "article"},
        {"title": "Refactoring Guru - Design Patterns & OOP Principles", "url": "https://refactoring.guru/design-patterns", "type": "article"},
    ],
    "Systems Design": [
        {"title": "System Design Primer (GitHub)", "url": "https://github.com/donnemartin/system-design-primer", "type": "article"},
        {"title": "ByteByteGo - System Design Basics", "url": "https://bytebytego.com/", "type": "article"},
    ],
    "Security": [
        {"title": "OWASP Top Ten", "url": "https://owasp.org/www-project-top-ten/", "type": "article"},
        {"title": "GeeksforGeeks - Cryptography and Network Security", "url": "https://www.geeksforgeeks.org/cryptography-and-network-security/", "type": "article"},
    ],
    "Machine Learning": [
        {"title": "Google's Machine Learning Crash Course", "url": "https://developers.google.com/machine-learning/crash-course", "type": "course"},
        {"title": "GeeksforGeeks - Machine Learning", "url": "https://www.geeksforgeeks.org/machine-learning/", "type": "article"},
    ],
    "Software Engineering": [
        {"title": "GeeksforGeeks - Software Engineering", "url": "https://www.geeksforgeeks.org/software-engineering/", "type": "article"},
        {"title": "Martin Fowler's Blog - Software Design & Refactoring", "url": "https://martinfowler.com/", "type": "article"},
    ],
    "Computer Architecture": [
        {"title": "GeeksforGeeks - Computer Organization and Architecture", "url": "https://www.geeksforgeeks.org/computer-organization-and-architecture-tutorials/", "type": "article"},
        {"title": "Nand2Tetris - Build a Computer from First Principles", "url": "https://www.nand2tetris.org/", "type": "course"},
    ],
}

FALLBACK_RESOURCE = {
    "title": "GeeksforGeeks - Computer Science Subjects",
    "url": "https://www.geeksforgeeks.org/",
    "type": "article",
}


def get_resources_for_domain(domain: str) -> list[dict]:
    return DOMAIN_RESOURCES.get(domain, [FALLBACK_RESOURCE])