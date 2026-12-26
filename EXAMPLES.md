# ORCA V2.0.0 Examples

Every example below uses only verified ORCA V2.0.0 syntax, built-in functions, and modules (`ORCA 2.0.0`). Save any snippet as a `.orca` file and run it with:

```bash
python orca.py <filename>.orca
```

---

## 1. Hello World

```text
// hello_world.orca
display("Hello, World!")
```

Expected output:

```text
Hello, World!
```

---

## 2. Calculator

```text
// calculator.orca
a = float(input("Enter first number: "))
op = input("Enter operator (+, -, *, /, %): ").trim()
b = float(input("Enter second number: "))

if op == "+" {
    display(a + b)
} orif op == "-" {
    display(a - b)
} orif op == "*" {
    display(a * b)
} orif op == "/" {
    display(a / b)
} orif op == "%" {
    display(a % b)
} else {
    display("Unsupported operator: " + op)
}
```

---

## 3. Even/Odd Checker

```text
// even_odd.orca
n = int(input("Enter an integer: "))

if n % 2 == 0 {
    display(str(n) + " is even")
} else {
    display(str(n) + " is odd")
}
```

---

## 4. Factorial

```text
// factorial.orca
fn factorial(n) {
    if n < 0 {
        return null
    }
    result = 1
    each i in 1..n {
        result *= i
    }
    return result
}

display(factorial(0))
display(factorial(5))
```

Expected output:

```text
1
120
```

---

## 5. Fibonacci

```text
// fibonacci.orca
fn fibonacci(count) {
    a = 0
    b = 1
    result = []

    repeat count {
        result.append(a)
        next_val = a + b
        a = b
        b = next_val
    }

    return result
}

display(fibonacci(8))
```

Expected output:

```text
[0, 1, 1, 2, 3, 5, 8, 13]
```

---

## 6. List Operations & Negative Indexing

```text
// list_operations.orca
numbers = [10, 20, 30, 40]
numbers.append(50)
numbers.insert(1, 15)
numbers[0] = 5

display(numbers)
display(numbers[1:4])
display(numbers[-1])
display(numbers.index(30))

removed = numbers.pop()
display("Removed: " + str(removed))

numbers.reverse()
display(numbers)
display("Length: " + str(numbers.length()))
```

Expected output:

```text
[5, 15, 20, 30, 40, 50]
[15, 20, 30]
50
3
Removed: 50
[40, 30, 20, 15, 5]
Length: 5
```

---

## 7. Dictionary Operations

```text
// dictionary_operations.orca
student = {
    "name": "Nikhil",
    "age": 24,
    "scores": [88, 92, 95]
}

student["city"] = "Noida"

display(student["name"])
display(student.contains("city"))
display(student.keys())

student.remove("age")
display(student.length())
display(student)
```

Expected output:

```text
Nikhil
true
['name', 'age', 'scores', 'city']
3
{'name': 'Nikhil', 'scores': [88, 92, 95], 'city': 'Noida'}
```

---

## 8. Functions and Closures

```text
// closures.orca
fn make_counter(start = 0) {
    count = start

    fn next() {
        outer count
        count++
        return count
    }

    return next
}

counter = make_counter(start = 10)
display(counter())
display(counter())
display(counter())
```

Expected output:

```text
11
12
13
```

---

## 9. Student Marks Calculator

```text
// student_marks.orca
fn calculate_grade(avg) {
    if avg >= 90 {
        return "A+"
    } orif avg >= 80 {
        return "A"
    } orif avg >= 70 {
        return "B"
    } orif avg >= 60 {
        return "C"
    } else {
        return "D"
    }
}

marks = [85, 90, 78, 92, 88]
total = 0

each m in marks {
    total += m
}

average = total / marks.length()
display("Total: " + str(total))
display("Average: " + str(average))
display("Grade: " + calculate_grade(average))
```

Expected output:

```text
Total: 433
Average: 86.6
Grade: A
```

---

## 10. Number Guessing Game

```text
// guessing_game.orca
secret = random(1, 10)
guess = 0
attempts = 0

while guess != secret {
    guess = int(input("Guess a number (1-10): "))
    attempts++

    if guess < secret {
        display("Too low!")
    } orif guess > secret {
        display("Too high!")
    } else {
        display("Correct in " + str(attempts) + " attempts!")
    }
}
```

---

## 11. Exception Handling

```text
// error_handling.orca
try {
    throw "Invalid input"
} catch err {
    display("Caught: " + err)
} finally {
    display("Cleanup complete")
}
```

Expected output:

```text
Caught: Invalid input
Cleanup complete
```

---

## 12. Modules (`maths.orca`)

```text
// modules_example.orca
import maths

display(maths.add(2, 3))
display(maths.sqrt(16))
display(maths.round(3.14159, 2))
display(maths.factorial(5))
```

Expected output:

```text
5
4.0
3.14
120
```

---

## 13. Classes, Objects, and Inheritance

```text
// oop_example.orca
class Animal {
    fn init(name) {
        this.name = name
    }

    fn speak() {
        display(this.name + " speaks")
    }
}

class Dog extends Animal {
    fn init(name) {
        parent.init(name)
        this.treats = 0
    }

    fn speak() {
        parent.speak()
        this.treats++
        display(this.name + " barks")
    }
}

d = Dog("Rex")
d.speak()
d.treats += 2
display(d.treats)
```

Expected output:

```text
Rex speaks
Rex barks
3
```

---

## 14. File Operations

```text
// file_operations.orca
write("demo.txt", "Hello ORCA")
append("demo.txt", " V2!")
replace("demo.txt", "V2", "V2.0.0")
display(read("demo.txt"))
display(exists("demo.txt"))
delete("demo.txt")
```

Expected output:

```text
Hello ORCA V2.0.0
true
```