from pathlib import Path

from conan import ConanFile
from conan.tools.build import can_run
from conan.tools.cmake import CMake, cmake_layout


class TestPackageConan(ConanFile):
    settings = "os", "arch", "compiler", "build_type"
    generators = "CMakeDeps", "CMakeToolchain", "VirtualRunEnv"

    def requirements(self) -> None:
        self.requires(self.tested_reference_str)

    def layout(self) -> None:
        cmake_layout(self)

    def build(self) -> None:
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def test(self) -> None:
        if can_run(self):
            name = "consumer.exe" if self.settings.os == "Windows" else "consumer"
            executable = Path(self.cpp.build.bindir) / name
            command = f'"{executable.resolve()}"'
            if self.settings.os == "Windows":
                zoneinfo = self.dependencies["libical"].cpp_info.components["ical"].resdirs[0]
                command += f' "{zoneinfo}"'
            self.run(command, env="conanrun")
