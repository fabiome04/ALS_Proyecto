class AppInfo:
    @staticmethod
    def name():
        return "TutorTrack"

    @staticmethod
    def author():
        return "Fabio"

    @staticmethod
    def version():
        return "v1.0"

    @staticmethod
    def title():
        return f"{AppInfo.name()} {AppInfo.version()}"

    @staticmethod
    def complete_title():
        return f"{AppInfo.name()} ({AppInfo.author()}) {AppInfo.version()}"
