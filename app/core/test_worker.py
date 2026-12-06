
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
        repeat_count
    ):

        super().__init__()

        self.engine = engine
        self.selected_tests = selected_tests
        self.repeat_count = repeat_count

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

        # Simülasyon ilerlemesinin izlenebilmesi
        if result.source == "simulation":
            time.sleep(0.15)

    def stop(self):

        self.requestInterruption()
