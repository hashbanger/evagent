class ResultAggregator:
    def aggregate(self, results):

        final_result = {}

        for result in results:
            final_result.update(result)

        return final_result
