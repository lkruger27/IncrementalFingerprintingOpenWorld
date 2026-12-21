from aalpy.base import SUL
from ErrorAwareCacheTree import ErrorAwareCacheTree


class ErrorAwareCacheSUL(SUL):
    """
    System under learning that keeps a multiset of all queries in memory AND accounts for error persistence.
    This multiset/cache is encoded as a tree.
    """

    def __init__(self, sul: SUL, cache_type='tree'):
        super().__init__()
        self.sul = sul
        self.cache = ErrorAwareCacheTree()

    def query(self, word):
        """
        Performs a membership query on the SUL if and only if `word` is not a prefix of any trace in the cache.
        Before the query, pre() method is called and after the query post()
        method is called. Each letter in the word (input in the input sequence) is executed using the step method.

        Args:

            word: membership query (word consisting of letters/inputs)

        Returns:

            list of outputs, where the i-th output corresponds to the output of the system after the i-th input

        """
        self.cache.reset()
        seq = []
        for i in word:
            out = self.cache.step_in_cache_inp(i)
            if out is None:
                break
            seq.append(out)
            if out == 'error':
                cached_query = seq + \
                    ['error' for i in range(len(seq), len(word))]
                self.num_cached_queries += 1
                return tuple(cached_query)

        if len(seq) == len(word):
            self.num_cached_queries += 1
            return tuple(seq)

        # get outputs using default query method
        out = self.sul.query(word)

        # add input/outputs to tree
        self.cache.reset()
        for i, o in zip(word, out):
            self.cache.step_in_cache(i, o)
 
        self.num_queries += 1
        self.num_steps += len(word)
        return out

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
