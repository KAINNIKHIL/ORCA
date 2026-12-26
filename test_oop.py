
import subprocess
import sys
import tempfile
from pathlib import Path


ORCA_DIR = Path(__file__).resolve().parent
ORCA_SCRIPT = ORCA_DIR / "orca.py"


TEST_CASES = [
    {
        "name": "Class and object creation",
        "code": '''
class Person {
    fn greet() {
        display("Hello")
    }
}
p = Person()
p.greet()
''',
        "expected": "Hello",
    },
    {
        "name": "Instance properties",
        "code": '''
class Person {}
p = Person()
p.name = "Nikhil"
display(p.name)
''',
        "expected": "Nikhil",
    },
    {
        "name": "Constructor and this",
        "code": '''
class Person {
    fn init(name) {
        this.name = name
    }
    fn introduce() {
        display(this.name)
    }
}
p = Person("Nikhil")
p.introduce()
''',
        "expected": "Nikhil",
    },
    {
        "name": "Method arguments and return",
        "code": '''
class Calculator {
    fn add(a, b) {
        return a + b
    }
}
c = Calculator()
display(c.add(10, 20))
''',
        "expected": "30",
    },
    {
        "name": "Inheritance",
        "code": '''
class Animal {
    fn speak() {
        display("Animal speaks")
    }
}
class Dog extends Animal {
    fn bark() {
        display("Woof!")
    }
}
d = Dog()
d.speak()
d.bark()
''',
        "expected": "Animal speaks\nWoof!",
    },
    {
        "name": "Method overriding",
        "code": '''
class Animal {
    fn speak() {
        display("Animal speaks")
    }
}
class Dog extends Animal {
    fn speak() {
        display("Dog barks")
    }
}
d = Dog()
d.speak()
''',
        "expected": "Dog barks",
    },
    {
        "name": "Parent method access",
        "code": '''
class Animal {
    fn speak() {
        display("Animal speaks")
    }
}
class Dog extends Animal {
    fn speak() {
        parent.speak()
        display("Dog barks")
    }
}
d = Dog()
d.speak()
''',
        "expected": "Animal speaks\nDog barks",
    },
    {
        "name": "Parent constructor",
        "code": '''
class Animal {
    fn init(name) {
        this.name = name
    }
}
class Dog extends Animal {
    fn init(name, breed) {
        parent.init(name)
        this.breed = breed
    }
    fn show() {
        display(this.name)
        display(this.breed)
    }
}
d = Dog("Tommy", "Labrador")
d.show()
''',
        "expected": "Tommy\nLabrador",
    },
    {
        "name": "Three-level inheritance",
        "code": '''
class Animal {
    fn speak() {
        display("Animal speaks")
    }
}
class Dog extends Animal {
    fn speak() {
        parent.speak()
        display("Dog barks")
    }
}
class Puppy extends Dog {
    fn speak() {
        parent.speak()
        display("Puppy sound")
    }
}
p = Puppy()
p.speak()
''',
        "expected": "Animal speaks\nDog barks\nPuppy sound",
    },
]


def run_test(test_case):
    with tempfile.TemporaryDirectory() as temp_dir:
        file_path = Path(temp_dir) / "test.orca"
        file_path.write_text(test_case["code"], encoding="utf-8")

        result = subprocess.run(
            [
                sys.executable,
                str(ORCA_SCRIPT),
                str(file_path),
            ],
            capture_output=True,
            text=True,
            cwd=ORCA_DIR,
            timeout=10,
        )

        output = result.stdout + result.stderr

        assert result.returncode == 0, (
            f"{test_case['name']} failed.\n"
            f"Output:\n{output}"
        )

        assert test_case["expected"] in result.stdout, (
            f"{test_case['name']}: Expected output not found.\n"
            f"Expected:\n{test_case['expected']}\n"
            f"Actual:\n{result.stdout}"
        )

        print(f"PASSED: {test_case['name']}")


def run_all_tests():
    print("=== ORCA OOP Tests ===\n")

    for test_case in TEST_CASES:
        run_test(test_case)

    print("\nAll OOP tests passed!")


if __name__ == "__main__":
    run_all_tests()
