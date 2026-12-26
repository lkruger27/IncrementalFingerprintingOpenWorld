from aalpy.base import SUL


class DelayedErrorAwareSUL(SUL):
    """
    Wrapper around the SUL which ensures that after observing an error output, the error output is returned and afterwards only 'error'
    """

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
        if self.error_observed:
            return 'error'

        output = self.automaton.step(letter)

        if output in self.error_outputs:
            self.error_observed = True

        return output

    def post(self):
        pass
