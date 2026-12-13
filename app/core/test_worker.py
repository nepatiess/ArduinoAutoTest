
import time

from PySide6.QtCore import QThread, Signal


class TestWorker(QThread):

    result_ready = Signal(object, int, int, int)
    tests_completed = Signal(object)
    error_occurred = Signal(str)

    def __init__(
        self,
        engine,
        selected_tests,
        repeat_count,
        display_delay=0.0
    ):

        super().__init__()

        self.engine = engine
        self.selected_tests = selected_tests
        self.repeat_count = repeat_count
        self.display_delay = max(0.0, float(display_delay))

    def run(self):

        try:

            results = self.engine.run_tests(
                selected_tests=self.selected_tests,
                repeat_count=self.repeat_count,
                on_result=self.handle_result,
                should_stop=self.isInterruptionRequested
            )

            self.tests_completed.emit(results)

        except Exception as error:

            self.error_occurred.emit(str(error))

    def handle_result(
        self,
        result,
        completed,
        total,
        repeat_number
    ):

        self.result_ready.emit(
            result,
            completed,
            total,
            repeat_number
        )

        # Son testin sonucu LCD üzerinde kalır; ek bekleme gerekmez.
        if completed >= total:
            return

        delay = self.display_delay
        if result.source == "simulation":
            delay = max(delay, 0.15)

        # Bekleme sırasında durdurma isteğini düzenli kontrol et.
        deadline = time.monotonic() + delay
        while not self.isInterruptionRequested():
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            time.sleep(min(0.05, remaining))

    def stop(self):

        self.requestInterruption()
