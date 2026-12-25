from pathlib import Path
from typing import ClassVar

from conan import ConanFile
from conan.errors import ConanInvalidConfiguration
from conan.tools.cmake import CMake, CMakeToolchain, cmake_layout
from conan.tools.files import copy, get, replace_in_file, rmdir

required_conan_version = ">=2.0"


class LibicalConan(ConanFile):
    name = "libical"
    package_type = "library"
    license = "(LGPL-2.1-only OR MPL-2.0) AND BSD-3-Clause AND CC0-1.0"
    homepage = "https://libical.github.io/libical/"
    url = "https://github.com/conan-io/conan-center-index"
    description = "C library for parsing and generating iCalendar data"
    topics = ("calendar", "icalendar", "rfc5545")
    settings = "os", "arch", "compiler", "build_type"
    options: ClassVar[dict] = {"shared": [True, False], "fPIC": [True, False]}
    default_options: ClassVar[dict] = {"shared": False, "fPIC": True}

    def validate(self) -> None:
        if self.settings.os in ("WindowsStore", "WindowsCE"):
            raise ConanInvalidConfiguration(f"{self.ref} only supports desktop Windows on Microsoft platforms")

    def config_options(self) -> None:
        if self.settings.os == "Windows":
            self.options.rm_safe("fPIC")

    def configure(self) -> None:
        if self.options.shared:
            self.options.rm_safe("fPIC")
        self.settings.rm_safe("compiler.cppstd")
        self.settings.rm_safe("compiler.libcxx")

    def layout(self) -> None:
        cmake_layout(self, src_folder="src")

    def build_requirements(self) -> None:
        self.tool_requires("cmake/[>=3.20 <4]")
        if self.settings_build.os == "Windows":
            self.tool_requires("strawberryperl/[>=5.32 <6]")

    def source(self) -> None:
        get(self, **self.conan_data["sources"][self.version], strip_root=True)
        # Keep the application-relative suffix used by the Windows zoneinfo lookup.
        replace_in_file(self, str(Path(self.source_folder) / "src/libical/CMakeLists.txt"),
                        'set(PACKAGE_DATA_DIR "${CMAKE_INSTALL_PREFIX}/share/libical")',
                        'set(PACKAGE_DATA_DIR "./share/libical")')

    def generate(self) -> None:
        toolchain = CMakeToolchain(self)
        toolchain.variables["LIBICAL_STATIC"] = not self.options.shared
        toolchain.variables["LIBICAL_CXX_BINDINGS"] = False
        toolchain.variables["LIBICAL_JAVA_BINDINGS"] = False
        toolchain.variables["LIBICAL_GOBJECT_INTROSPECTION"] = False
        toolchain.variables["LIBICAL_GLIB"] = False
        toolchain.variables["LIBICAL_BUILD_DOCS"] = False
        toolchain.variables["LIBICAL_BUILD_EXAMPLES"] = False
        toolchain.variables["LIBICAL_BUILD_TESTING"] = False
        toolchain.variables["LIBICAL_ENABLE_BUILTIN_TZDATA"] = self.settings.os == "Windows"
        toolchain.variables["CMAKE_DISABLE_FIND_PACKAGE_ICU"] = True
        toolchain.variables["CMAKE_DISABLE_FIND_PACKAGE_BerkeleyDB"] = True
        toolchain.generate()

    def build(self) -> None:
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def package(self) -> None:
        CMake(self).install()
        package = Path(self.package_folder)
        source = Path(self.source_folder)
        if self.settings.os == "Windows":
            # Upstream installs only selected directories, omitting aliases listed in zones.tab.
            copy(self, "*.ics", str(source / "zoneinfo"), str(package / "share" / "libical" / "zoneinfo"))
        licenses = str(package / "licenses")
        copy(self, "LICENSE.txt", str(source), licenses, keep_path=False)
        copy(self, "3RDPARTY.md", str(source), licenses, keep_path=False)
        for license_name in ("LGPL-2.1-only", "MPL-2.0", "BSD-3-Clause", "CC0-1.0"):
            copy(self, f"{license_name}.txt", str(source / "LICENSES"), licenses)
        rmdir(self, str(package / "lib" / "cmake"))
        rmdir(self, str(package / "lib" / "pkgconfig"))

    def package_info(self) -> None:
        self.cpp_info.set_property("cmake_file_name", "LibIcal")
        self.cpp_info.set_property("cmake_target_name", "LibIcal::LibIcal")
        for name in ("ical", "icalss", "icalvcal", "icalvcard"):
            component = self.cpp_info.components[name]
            component.set_property("cmake_target_name", name)
            # MSVC adds a prefix to static archives, but not necessarily to import libraries.
            prefixed = Path(self.package_folder) / "lib" / f"lib{name}.lib"
            component.libs = [f"lib{name}" if prefixed.is_file() else name]
            if name != "ical":
                component.requires = ["ical"]
        if self.settings.os == "Windows":
            self.cpp_info.components["ical"].resdirs = ["share/libical/zoneinfo"]
        if not self.options.shared and self.settings.os in ("Linux", "FreeBSD"):
            self.cpp_info.components["ical"].system_libs = ["pthread"]
