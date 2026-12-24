import os

from conan import ConanFile
from conan.tools.build import can_run
from conan.tools.cmake import CMake, cmake_layout
from conan.tools.files import save


class EditorConfigTestPackage(ConanFile):
    settings = "os", "arch", "compiler", "build_type"
    generators = "CMakeDeps", "CMakeToolchain"

    def requirements(self):
        self.requires(self.tested_reference_str)

    def layout(self):
        cmake_layout(self)

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def test(self):
        if can_run(self):
            save(self, os.path.join(self.build_folder, ".editorconfig"),
                 "root = true\n\n[*.c]\nindent_style = space\nindent_size = 3\n")
            target = os.path.join(self.build_folder, "example.c")
            executable = os.path.join(self.cpp.build.bindirs[0], "example")
            self.run(f'"{executable}" "{target}"', env="conanrun")
