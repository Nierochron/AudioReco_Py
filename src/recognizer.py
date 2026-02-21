import speech_recognition as sr


class SpeechRecognizer:
    def __init__(self):
        self.recorder = sr.Recognizer()
        self.language = "ru-RU"
        self.languages = {
            "ru": "ru-RU",
            "en": "en-US",
            "uk": "uk-UA",
            "de": "de-DE"
        }

    def set_language(self, language):
        lang_code = language.lower()
        if lang_code not in self.languages:
            raise ValueError(
                f"Unsupported language. Available: {', '.join(self.languages.keys())}"
            )
        self.language = self.languages[lang_code]

    def recognize_speech(self, audio_data):
        return self.recorder.recognize_google(
            audio_data,
            language=self.language
        )