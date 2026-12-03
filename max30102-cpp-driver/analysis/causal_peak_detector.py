class CausalPeakDetector:

    def __init__(
        self,
        refractory_samples=30,
        alpha=0.1,
        beta=0.4
    ):

        self.previous = None
        self.previous_previous = None

        self.sample_index = -1
        self.last_peak_index = None

        self.refractory_samples = refractory_samples

        self.alpha = alpha
        self.beta = beta

        self.peak_estimate = 1000.0

    def process(self, x):

        self.sample_index += 1

        peak_detected = False

        if (
            self.previous is not None
            and self.previous_previous is not None
        ):

            candidate = (
                self.previous > self.previous_previous
                and self.previous > x
            )

            candidate_index = self.sample_index - 1

            threshold = self.beta * self.peak_estimate

            if candidate and self.previous >= threshold:

                if (
                    self.last_peak_index is None
                    or candidate_index - self.last_peak_index
                    >= self.refractory_samples
                ):

                    peak_detected = True

                    self.last_peak_index = candidate_index

                    self.peak_estimate += self.alpha * (
                        self.previous - self.peak_estimate
                    )

        self.previous_previous = self.previous
        self.previous = x

        return peak_detected