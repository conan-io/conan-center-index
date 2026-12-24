from conan import ConanFile
from conan.tools.build import can_run
from conan.tools.cmake import cmake_layout, CMake
import os


class TestPackageConan(ConanFile):
    settings = "os", "arch", "compiler", "build_type"
    generators = "CMakeDeps", "CMakeToolchain", "VirtualRunEnv"
    test_type = "explicit"

    def requirements(self):
        self.requires(self.tested_reference_str, run=True)

    def layout(self):
        cmake_layout(self)

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def test(self):
        # A cross-built executable cannot run here, but the rules must still be packaged.
        package = self.dependencies["libmagic"]
        database = os.path.join(package.package_folder, "res", "magic.mgc")
        if not os.path.isfile(database) or not os.path.getsize(database):
            raise RuntimeError("Missing or empty libmagic database")
        if can_run(self):
            suffix = ".exe" if self.settings.os == "Windows" else ""
            program = os.path.join(package.cpp_info.bindirs[0], "file" + suffix)
            self.run(f'"{program}" --version', env="conanrun")
            bin_path = os.path.join(self.cpp.build.bindir, "test_package" + suffix)
            self.run(f'"{bin_path}"', env="conanrun")
