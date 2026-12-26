from aalpy.base import SUL
from ErrorAwareCacheTree import ErrorAwareCacheTree


class ErrorAwareCacheSUL(SUL):
    """
    System under learning that keeps a multiset of all queries in memory AND accounts for error persistence.
    This multiset/cache is encoded as a tree.
    """

    def __init__(self, sul: SUL, error_outputs, cache_type='tree'):
        super().__init__()
        self.sul = sul
        self.cache = ErrorAwareCacheTree()
        self.error_outputs = error_outputs

    def query(self, word):
        """
        Performs a membership query on the SUL if and only if `word` is not a prefix of any trace in the cache.
        Before the query, pre() method is called and after the query post()
        method is called. 

        Each letter in the word (input in the input sequence) is executed using the step method.
        If an error output is encountered, we do not pose the remainder of the input sequence but append 'error'.
        These skipped inputs do not count towards the step count.

        """
        self.cache.reset()
        seq = []
        for i in word:
            out = self.cache.step_in_cache_inp(i)
            if out is None:
                break
            seq.append(out)
            if out in self.error_outputs:
                cached_query = seq + \
                    ['error' for i in range(len(seq), len(word))]
                self.num_cached_queries += 1
                return tuple(cached_query)

        if len(seq) == len(word):
            self.num_cached_queries += 1
            return tuple(seq)

        # get outputs using default query method
        seq = []
        self.pre()
        for letter in word:
            out = self.step(letter)
            self.num_steps += 1
            seq.append(out)
            if out in self.error_outputs:
                seq = seq + \
                    ['error' for i in range(len(seq), len(word))]
                break
        self.post()
        self.num_queries += 1

        # add input/outputs to tree
        self.cache.reset()
        for i, o in zip(word, seq):
            self.cache.step_in_cache(i, o)

        return seq

    def pre(self):
        """
        Reset the system under learning and current node in the cache tree.
        """
        self.cache.reset()
        self.sul.pre()

    def post(self):
        self.sul.post()

    def step(self, letter):
        """
        Executes an action on the system under learning, adds it to the cache and returns its result.

        Args:

           letter: Single input that is executed on the SUL.

        Returns:

           Output received after executing the input.

        """
        out = self.sul.step(letter)
        self.cache.step_in_cache(letter, out)
        return out
