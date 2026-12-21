from aalpy.base import SUL


class ErrorAwareSUL(SUL):
    def __init__(self, automaton, error_outputs):
        super().__init__()
        self.automaton = automaton
        self.error_outputs = error_outputs

    def pre(self):
        self.automaton.reset_to_initial()

    def step(self, letter=None):
        """
        Returns the step output or error if the output is in the error outputs
        """
        output = self.automaton.step(letter)
        if output not in self.error_outputs:
            return output
        return 'error'

    def post(self):
        pass

class DelayedErrorAwareSUL(SUL):
    def __init__(self, automaton, error_outputs):
        super().__init__()
        self.automaton = automaton
        self.error_outputs = error_outputs
        self.error_observed = False

    def pre(self):
        self.automaton.reset_to_initial()
        self.error_observed = False

    def step(self, letter=None):
        """
        Returns the step output or error if the output is in the error outputs
        """
        output = self.automaton.step(letter)
        if self.error_observed:
            return 'error'
        elif output in self.error_outputs:
            self.error_observed = True
        return output

    def post(self):
        pass