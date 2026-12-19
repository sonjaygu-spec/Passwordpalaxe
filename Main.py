import hashlib
import itertools
import string
import threading

from kivy.app import App
from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.spinner import Spinner
from kivy.uix.progressbar import ProgressBar


class PasswordLab(App):

    def build(self):
        self.stop_event = threading.Event()

        layout = BoxLayout(
            orientation="vertical",
            padding=20,
            spacing=12
        )

        layout.add_widget(Label(
            text="ANDROID PASSWORD LAB",
            font_size=24
        ))

        layout.add_widget(Label(
            text="Offline SHA-256 password auditor"
        ))

        self.hash_input = TextInput(
            hint_text="Enter SHA-256 hash",
            multiline=False
        )
        layout.add_widget(self.hash_input)

        self.charset = Spinner(
            text="Lowercase letters",
            values=[
                "Lowercase letters",
                "Letters and numbers"
            ],
            size_hint_y=None,
            height=50
        )
        layout.add_widget(self.charset)

        self.length = TextInput(
            text="3",
            hint_text="Maximum length (1-4)",
            multiline=False,
            input_filter="int"
        )
        layout.add_widget(self.length)

        self.progress = ProgressBar(
            max=100,
            value=0
        )
        layout.add_widget(self.progress)

        self.status = Label(
            text="Ready"
        )
        layout.add_widget(self.status)

        self.start_button = Button(
            text="START TEST",
            size_hint_y=None,
            height=55
        )
        self.start_button.bind(
            on_press=self.start_test
        )
        layout.add_widget(self.start_button)

        stop_button = Button(
            text="STOP",
            size_hint_y=None,
            height=55
        )
        stop_button.bind(
            on_press=self.stop_test
        )
        layout.add_widget(stop_button)

        return layout

    def start_test(self, instance):

        target = self.hash_input.text.strip().lower()

        if len(target) != 64 or any(
            c not in string.hexdigits for c in target
        ):
            self.status.text = "Enter a valid SHA-256 hash"
            return

        try:
            max_length = int(self.length.text)
        except ValueError:
            self.status.text = "Enter a length from 1 to 4"
            return

        if not 1 <= max_length <= 4:
            self.status.text = "Maximum length is 4"
            return

        self.stop_event.clear()
        self.progress.value = 0
        self.start_button.disabled = True

        threading.Thread(
            target=self.crack,
            args=(target, max_length),
            daemon=True
        ).start()

    def crack(self, target, max_length):

        chars = string.ascii_lowercase

        if self.charset.text == "Letters and numbers":
            chars += string.digits

        total = sum(
            len(chars) ** n
            for n in range(1, max_length + 1)
        )

        attempts = 0

        for length in range(1, max_length + 1):

            for item in itertools.product(
                chars, repeat=length
            ):

                if self.stop_event.is_set():
                    Clock.schedule_once(
                        lambda dt: self.finish("Stopped")
                    )
                    return

                guess = "".join(item)
                attempts += 1

                result = hashlib.sha256(
                    guess.encode()
                ).hexdigest()

                if result == target:
                    Clock.schedule_once(
                        lambda dt, g=guess:
                        self.finish("FOUND: " + g)
                    )
                    return

                if attempts % 1000 == 0:
                    percent = attempts / total * 100

                    Clock.schedule_once(
                        lambda dt, p=percent, a=attempts:
                        self.update_progress(p, a)
                    )

        Clock.schedule_once(
            lambda dt: self.finish("Not found")
        )

    def update_progress(self, percent, attempts):
        self.progress.value = percent
        self.status.text = (
            f"Attempts: {attempts:,} | "
            f"Progress: {percent:.1f}%"
        )

    def finish(self, message):
        self.status.text = message
        self.start_button.disabled = False

    def stop_test(self, instance):
        self.stop_event.set()


PasswordLab().run()
