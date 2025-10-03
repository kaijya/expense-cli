from abc import ABC, abstractmethod

class BaseModule(ABC):
    @property
    @abstractmethod
    def name(self):
        pass

    @property
    @abstractmethod
    def description(self):
        pass

    @property
    @abstractmethod
    def cli_command(self):
        pass

    @property
    def priority(self):
        return 50

    @abstractmethod
    def run(self):
        pass
