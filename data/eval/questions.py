"""
Evaluation dataset for Python documentation assistant.

Contains 50+ questions covering different types:
- Lookup questions (single version)
- Comparison questions (both versions)
- Troubleshooting questions
"""

EVAL_QUESTIONS = [
    # Lookup questions - Python 3.12
    {
        "id": "q001",
        "type": "lookup",
        "version": "3.12",
        "question": "How do I parse a TOML file in Python 3.12?",
        "expected_keywords": ["tomllib", "load", "rb", "binary"],
    },
    {
        "id": "q002",
        "type": "lookup",
        "version": "3.12",
        "question": "What is the syntax for pattern matching in Python 3.12?",
        "expected_keywords": ["match", "case", "pattern"],
    },
    {
        "id": "q003",
        "type": "lookup",
        "version": "3.12",
        "question": "How do I use f-strings with format specifiers?",
        "expected_keywords": ["f-string", "format", "specification"],
    },
    {
        "id": "q004",
        "type": "lookup",
        "version": "3.12",
        "question": "What are the built-in exception types in Python?",
        "expected_keywords": ["exception", "Error", "built-in"],
    },
    {
        "id": "q005",
        "type": "lookup",
        "version": "3.12",
        "question": "How do I work with JSON data in Python?",
        "expected_keywords": ["json", "loads", "dumps", "load", "dump"],
    },
    {
        "id": "q006",
        "type": "lookup",
        "version": "3.12",
        "question": "What is the difference between '==' and 'is' in Python?",
        "expected_keywords": ["==", "is", "identity", "equality"],
    },
    {
        "id": "q007",
        "type": "lookup",
        "version": "3.12",
        "question": "How do I create a virtual environment?",
        "expected_keywords": ["venv", "virtualenv", "python -m venv"],
    },
    {
        "id": "q008",
        "type": "lookup",
        "version": "3.12",
        "question": "What is the syntax for list comprehensions?",
        "expected_keywords": ["list", "comprehension", "for", "in", "if"],
    },
    {
        "id": "q009",
        "type": "lookup",
        "version": "3.12",
        "question": "How do I handle file I/O in Python?",
        "expected_keywords": ["open", "read", "write", "file", "with"],
    },
    {
        "id": "q010",
        "type": "lookup",
        "version": "3.12",
        "question": "What are decorators and how do I use them?",
        "expected_keywords": ["decorator", "@", "function", "wrapper"],
    },

    # Lookup questions - Python 3.9
    {
        "id": "q011",
        "type": "lookup",
        "version": "3.9",
        "question": "How do I parse JSON in Python 3.9?",
        "expected_keywords": ["json", "loads", "dumps"],
    },
    {
        "id": "q012",
        "type": "lookup",
        "version": "3.9",
        "question": "What is the syntax for f-strings in Python 3.9?",
        "expected_keywords": ["f-string", "format", "{}"],
    },
    {
        "id": "q013",
        "type": "lookup",
        "version": "3.9",
        "question": "How do I use the walrus operator?",
        "expected_keywords": [":=", "assignment", "expression"],
    },
    {
        "id": "q014",
        "type": "lookup",
        "version": "3.9",
        "question": "What are type hints in Python 3.9?",
        "expected_keywords": ["type", "hint", "annotation", "typing"],
    },
    {
        "id": "q015",
        "type": "lookup",
        "version": "3.9",
        "question": "How do I work with dictionaries?",
        "expected_keywords": ["dict", "dictionary", "key", "value"],
    },

    # Comparison questions
    {
        "id": "q016",
        "type": "compare",
        "version": None,
        "question": "What are the differences between Python 3.9 and 3.12?",
        "expected_keywords": ["3.9", "3.12", "difference", "new", "removed"],
    },
    {
        "id": "q017",
        "type": "compare",
        "version": None,
        "question": "Compare pattern matching in Python 3.9 vs 3.12",
        "expected_keywords": ["pattern", "match", "case", "3.9", "3.12"],
    },
    {
        "id": "q018",
        "type": "compare",
        "version": None,
        "question": "What changed in error handling between Python 3.9 and 3.12?",
        "expected_keywords": ["error", "exception", "3.9", "3.12"],
    },
    {
        "id": "q019",
        "type": "compare",
        "version": None,
        "question": "How do f-strings differ between Python 3.9 and 3.12?",
        "expected_keywords": ["f-string", "format", "3.9", "3.12"],
    },
    {
        "id": "q020",
        "type": "compare",
        "version": None,
        "question": "Compare type hints support in Python 3.9 and 3.12",
        "expected_keywords": ["type", "hint", "annotation", "3.9", "3.12"],
    },

    # Troubleshooting questions
    {
        "id": "q021",
        "type": "troubleshoot",
        "version": "3.12",
        "question": "I get ModuleNotFoundError for tomllib - how do I fix it?",
        "expected_keywords": ["tomllib", "ModuleNotFoundError", "install", "import"],
    },
    {
        "id": "q022",
        "type": "troubleshoot",
        "version": "3.12",
        "question": "SyntaxError when using match statement - what am I doing wrong?",
        "expected_keywords": ["match", "case", "syntax", "pattern"],
    },
    {
        "id": "q023",
        "type": "troubleshoot",
        "version": "3.9",
        "question": "TypeError when using walrus operator in Python 3.9",
        "expected_keywords": ["walrus", ":=", "TypeError", "3.9"],
    },
    {
        "id": "q024",
        "type": "troubleshoot",
        "version": "3.12",
        "question": "IndentationError with match/case blocks",
        "expected_keywords": ["indentation", "match", "case", "error"],
    },
    {
        "id": "q025",
        "type": "troubleshoot",
        "version": "3.12",
        "question": "ImportError when trying to use tomllib in Python 3.12",
        "expected_keywords": ["tomllib", "import", "error", "module"],
    },

    # Additional lookup questions - more diverse topics
    {
        "id": "q026",
        "type": "lookup",
        "version": "3.12",
        "question": "How do I use asyncio for concurrent programming?",
        "expected_keywords": ["asyncio", "async", "await", "coroutine"],
    },
    {
        "id": "q027",
        "type": "lookup",
        "version": "3.12",
        "question": "What is the pathlib module for?",
        "expected_keywords": ["pathlib", "Path", "file", "path"],
    },
    {
        "id": "q028",
        "type": "lookup",
        "version": "3.12",
        "question": "How do I use dataclasses?",
        "expected_keywords": ["dataclass", "field", "class", "decorator"],
    },
    {
        "id": "q029",
        "type": "lookup",
        "version": "3.12",
        "question": "What is the difference between 'is' and '==' operators?",
        "expected_keywords": ["is", "==", "identity", "equality"],
    },
    {
        "id": "q030",
        "type": "lookup",
        "version": "3.12",
        "question": "How do I use context managers?",
        "expected_keywords": ["context", "manager", "with", "__enter__", "__exit__"],
    },

    # More comparison questions
    {
        "id": "q031",
        "type": "compare",
        "version": None,
        "question": "What are the main differences between Python 3.9 and 3.12?",
        "expected_keywords": ["3.9", "3.12", "new", "removed", "changed"],
    },
    {
        "id": "q032",
        "type": "compare",
        "version": None,
        "question": "Compare asyncio support in Python 3.9 vs 3.12",
        "expected_keywords": ["asyncio", "async", "await", "3.9", "3.12"],
    },
    {
        "id": "q033",
        "type": "compare",
        "version": None,
        "question": "How does exception handling differ between versions?",
        "expected_keywords": ["exception", "error", "3.9", "3.12"],
    },
    {
        "id": "q034",
        "type": "compare",
        "version": None,
        "question": "Compare type annotation features in Python 3.9 and 3.12",
        "expected_keywords": ["type", "annotation", "3.9", "3.12"],
    },
    {
        "id": "q035",
        "type": "compare",
        "version": None,
        "question": "What new syntax features were added in Python 3.12?",
        "expected_keywords": ["3.12", "new", "syntax", "feature"],
    },

    # More troubleshooting questions
    {
        "id": "q036",
        "type": "troubleshoot",
        "version": "3.12",
        "question": "AttributeError when accessing class attribute",
        "expected_keywords": ["AttributeError", "class", "attribute", "error"],
    },
    {
        "id": "q037",
        "type": "troubleshoot",
        "version": "3.12",
        "question": "ValueError when converting string to int",
        "expected_keywords": ["ValueError", "int", "string", "conversion"],
    },
    {
        "id": "q038",
        "type": "troubleshoot",
        "version": "3.9",
        "question": "KeyError when accessing dictionary",
        "expected_keywords": ["KeyError", "dictionary", "key", "access"],
    },
    {
        "id": "q039",
        "type": "troubleshoot",
        "version": "3.12",
        "question": "TypeError with NoneType - how to fix?",
        "expected_keywords": ["TypeError", "NoneType", "None", "fix"],
    },
    {
        "id": "q040",
        "type": "troubleshoot",
        "version": "3.12",
        "question": "FileNotFoundError when opening file",
        "expected_keywords": ["FileNotFoundError", "file", "open", "path"],
    },

    # Additional diverse questions
    {
        "id": "q041",
        "type": "lookup",
        "version": "3.12",
        "question": "How do I use generators and yield?",
        "expected_keywords": ["generator", "yield", "function", "iteration"],
    },
    {
        "id": "q042",
        "type": "lookup",
        "version": "3.12",
        "question": "What is the difference between 'append' and 'extend' for lists?",
        "expected_keywords": ["append", "extend", "list", "difference"],
    },
    {
        "id": "q043",
        "type": "lookup",
        "version": "3.12",
        "question": "How do I use the 'with' statement for file handling?",
        "expected_keywords": ["with", "file", "open", "context"],
    },
    {
        "id": "q044",
        "type": "lookup",
        "version": "3.12",
        "question": "What are lambda functions?",
        "expected_keywords": ["lambda", "function", "anonymous", "expression"],
    },
    {
        "id": "q045",
        "type": "lookup",
        "version": "3.12",
        "question": "How do I sort a dictionary by value?",
        "expected_keywords": ["sort", "dictionary", "value", "sorted"],
    },

    # More comparison questions
    {
        "id": "q046",
        "type": "compare",
        "version": None,
        "question": "Compare dataclasses support between Python versions",
        "expected_keywords": ["dataclass", "class", "3.9", "3.12"],
    },
    {
        "id": "q047",
        "type": "compare",
        "version": None,
        "question": "What improvements were made to error messages in Python 3.12?",
        "expected_keywords": ["error", "message", "3.12", "improvement"],
    },
    {
        "id": "q048",
        "type": "compare",
        "version": None,
        "question": "Compare typing module features in Python 3.9 and 3.12",
        "expected_keywords": ["typing", "type", "3.9", "3.12"],
    },
    {
        "id": "q049",
        "type": "compare",
        "version": None,
        "question": "How does decorator syntax differ between versions?",
        "expected_keywords": ["decorator", "syntax", "3.9", "3.12"],
    },
    {
        "id": "q050",
        "type": "compare",
        "version": None,
        "question": "Compare built-in function support in Python 3.9 and 3.12",
        "expected_keywords": ["built-in", "function", "3.9", "3.12"],
    },

    # Final troubleshooting questions
    {
        "id": "q051",
        "type": "troubleshoot",
        "version": "3.12",
        "question": "RecursionError - maximum recursion depth exceeded",
        "expected_keywords": ["RecursionError", "recursion", "depth", "fix"],
    },
    {
        "id": "q052",
        "type": "troubleshoot",
        "version": "3.12",
        "question": "ZeroDivisionError when dividing by zero",
        "expected_keywords": ["ZeroDivisionError", "division", "zero", "error"],
    },
    {
        "id": "q053",
        "type": "troubleshoot",
        "version": "3.12",
        "question": "IndexError when accessing list element",
        "expected_keywords": ["IndexError", "list", "index", "access"],
    },
    {
        "id": "q054",
        "type": "troubleshoot",
        "version": "3.12",
        "question": "ImportError when importing module",
        "expected_keywords": ["ImportError", "import", "module", "error"],
    },
    {
        "id": "q055",
        "type": "troubleshoot",
        "version": "3.12",
        "question": "RuntimeError - dictionary changed size during iteration",
        "expected_keywords": ["RuntimeError", "dictionary", "iteration", "size"],
    },
]
