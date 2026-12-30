import os

from conan import ConanFile
from conan.tools.build import can_run
from conan.tools.cmake import CMake, CMakeToolchain, cmake_layout
from conan.tools.files import copy


class TestPackageConan(ConanFile):
    settings = "os", "arch", "compiler", "build_type"
    generators = "CMakeDeps", "VirtualRunEnv"
    test_type = "explicit"

    def requirements(self):
        self.requires(self.tested_reference_str)

    def layout(self):
        cmake_layout(self)

    def generate(self):
        tc = CMakeToolchain(self)
        tc.cache_variables["WITH_CUDA"] = self.dependencies["onnxruntime"].options.with_cuda
        tc.generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def test(self):
        if can_run(self):
            bindir = self.cpp.build.bindir
            if self.settings.os == "Windows" and self.dependencies["onnxruntime"].options.shared:
                # Windows searches System32 before PATH, so put the packaged DLL beside the executable.
                for src in self.dependencies["onnxruntime"].cpp_info.bindirs:
                    copy(self, "*.dll", src, os.path.join(self.build_folder, bindir))
            bin_path = os.path.join(bindir, "test_package")
            self.run(bin_path, env="conanrun")
