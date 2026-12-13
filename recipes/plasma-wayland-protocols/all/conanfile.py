"""Package protocol XML and the relocatable upstream CMake identity."""

from pathlib import Path

from conan import ConanFile
from conan.tools.cmake import CMake, CMakeToolchain, cmake_layout
from conan.tools.files import copy, get, replace_in_file

required_conan_version = ">=2.0"


class PlasmaWaylandProtocolsConan(ConanFile):
    name = "plasma-wayland-protocols"
    description = "Wayland protocol XML files for KDE Plasma"
    url = "https://github.com/conan-io/conan-center-index"
    topics = ("kde", "plasma", "wayland", "protocols")
    settings = "os", "arch", "compiler", "build_type"
    license = "BSD-3-Clause AND LGPL-2.1-or-later AND MIT AND MIT-CMU"
    homepage = "https://invent.kde.org/libraries/plasma-wayland-protocols"

    def build_requirements(self) -> None:
        self.tool_requires("extra-cmake-modules/6.8.0")
        self.tool_requires("cmake/[>=3.16 <4]")

    def layout(self) -> None:
        cmake_layout(self, src_folder="src")

    def package_id(self) -> None:
        self.info.clear()

    def source(self) -> None:
        get(self, **self.conan_data["sources"][self.version], strip_root=True)
        # Installing protocol data only needs the common directories, not Qt's qtpaths.
        replace_in_file(self, str(Path(self.source_folder) / "CMakeLists.txt"),
                        "include(KDEInstallDirs)", "include(KDEInstallDirsCommon)")

    def generate(self) -> None:
        toolchain = CMakeToolchain(self)
        toolchain.variables["ECM_DIR"] = self.dependencies.build["extra-cmake-modules"].cpp_info.builddirs[0]
        toolchain.variables["BUILD_TESTING"] = False
        toolchain.variables["KDE_INSTALL_DATAROOTDIR"] = "share"
        toolchain.generate()

    def build(self) -> None:
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def package(self) -> None:
        CMake(self).install()
        copy(
            self,
            "*",
            str(Path(self.source_folder) / "LICENSES"),
            str(Path(self.package_folder) / "licenses"),
        )

    def package_info(self) -> None:
        self.cpp_info.set_property("cmake_find_mode", "none")
        self.cpp_info.builddirs = ["share/cmake/PlasmaWaylandProtocols"]
        self.cpp_info.resdirs = ["share/plasma-wayland-protocols"]
        self.cpp_info.includedirs = []
        self.cpp_info.libdirs = []
        self.cpp_info.bindirs = []
