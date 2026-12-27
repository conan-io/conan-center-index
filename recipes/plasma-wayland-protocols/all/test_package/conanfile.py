"""Validate the installed protocol inventory through its public CMake API."""

from conan import ConanFile
from conan.tools.cmake import CMake, cmake_layout


class TestPackageConan(ConanFile):
    settings = "os", "arch", "compiler", "build_type"
    test_type = "explicit"
    generators = "CMakeDeps", "CMakeToolchain"

    def requirements(self) -> None:
        self.requires(self.tested_reference_str)

    def layout(self) -> None:
        cmake_layout(self)

    def test(self) -> None:
        package = self.dependencies["plasma-wayland-protocols"].package_folder
        CMake(self).configure(variables={"TEST_PACKAGE_DIR": package.replace("\\", "/")})
