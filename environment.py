class Environment:
    def __init__(self, parent=None, scope_type="global"):
        self.values = {}
        self.parent = parent
        self.scope_type = scope_type
        self.nonlocal_names = set()
        self.assigned_names = set()

    def define(self, name, value):
        """Create a variable in the current scope."""
        self.values[name] = value

    def get(self, name):
        """Read a variable from the current or enclosing scopes."""
        if name in self.values:
            return self.values[name]

        if self.parent is not None:
            return self.parent.get(name)

        raise KeyError(name)

    def declare_nonlocal(self, name):
        if self.scope_type != "function":
            raise ValueError("nonlocal can only be used inside a function")

        if name in self.nonlocal_names:
            raise ValueError(f"Duplicate nonlocal declaration '{name}'")

        if name in self.values or name in self.assigned_names:
            raise ValueError(
                f"Cannot declare '{name}' as nonlocal after assignment"
            )

        self.nonlocal_names.add(name)
    
    def assign(self, name, value):
        # Update existing variable in current scope.
            # Track assignments inside the nearest function.
        current = self

        while current is not None:
            if current.scope_type == "function":
                current.assigned_names.add(name)
                break

            current = current.parent
        if name in self.values:
            self.values[name] = value
            return

        # Block scope: find the nearest variable in the
        # current function's scope chain.
        if self.scope_type == "block":
            current = self.parent

            while current is not None:
                if current.scope_type == "function":
                    # Let the function environment handle
                    # nonlocal declarations.
                    if name in current.nonlocal_names:
                        current.assign(name, value)
                        return

                    if name in current.values:
                        current.values[name] = value
                        return

                    break

                if name in current.values:
                    current.values[name] = value
                    return

                current = current.parent

            self.values[name] = value
            return

        # Function scope.
        if self.scope_type == "function":
            if name in self.nonlocal_names:
                current = self.parent

                while current is not None:
                    if (
                        current.scope_type == "function"
                        and name in current.values
                    ):
                        current.values[name] = value
                        return

                    current = current.parent

                raise KeyError(
                    f"Cannot find enclosing variable '{name}' "
                    "for nonlocal assignment"
                )

            self.values[name] = value
            return

        # Global or other scope.
        self.values[name] = value
