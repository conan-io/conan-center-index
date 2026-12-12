from conan import ConanFile
from conan.errors import ConanInvalidConfiguration
from conan.tools.build import check_min_cppstd
from conan.tools.files import copy, get, rmdir
from conan.tools.cmake import CMake, CMakeToolchain, cmake_layout
from conan.tools.scm import Version
import os

required_conan_version = ">=1.50.0"


class MagicEnumConan(ConanFile):
    name = "magic_enum"
    description = (
        "Header-only C++17 library provides static reflection for enums, work "
        "with any enum type without any macro or boilerplate code."
    )
    license = "MIT"
    url = "https://github.com/conan-io/conan-center-index"
    homepage = "https://github.com/Neargye/magic_enum"
    topics = ("cplusplus", "enum-to-string", "string-to-enum", "serialization",
              "reflection", "header-only", "compile-time")
    settings = "os", "arch", "compiler", "build_type"
    options = {
        "use_modules": [True, False],
        "module_import_std": [True, False],
    }
    default_options = {
        "use_modules": False,
        "module_import_std": False,
    }
    no_copy_source = True

    @property
    def _min_cppstd(self):
        if self.options.module_import_std:
            return "23"
        elif self.options.use_modules:
            return "20"
        else:
            return "17"

    def configure(self):
        if self.options.use_modules:
            self.package_type = "static-library"
        else:
            self.package_type = "header-library"

    def layout(self):
        cmake_layout(self, src_folder="src")

    def package_id(self):
        if self.package_type == "header-library":
            self.info.clear()

    def validate(self):
        if self.settings.compiler.get_safe("cppstd"):
            check_min_cppstd(self, self._min_cppstd)

        if self.options.module_import_std and not self.options.use_modules:
            raise ConanInvalidConfiguration("module_import_std requires use_modules")

        if Version(self.version) < "0.10.0":
            if self.options.use_modules:
                raise ConanInvalidConfiguration("use_modules requires at least version 0.10.0")

    def build_requirements(self):
        if Version(self.version) >= "0.10.0":
            if self.options.module_import_std:
                self.tool_requires("cmake/[>=4.5]")
            elif self.options.use_modules:
                self.tool_requires("cmake/[>=3.28]")
            else:
                self.tool_requires("cmake/[>=3.22]")

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)

    def generate(self):
        tc = CMakeToolchain(self)
        tc.cache_variables["MAGIC_ENUM_OPT_BUILD_EXAMPLES"] = False
        tc.cache_variables["MAGIC_ENUM_OPT_BUILD_TESTS"] = False
        tc.cache_variables["MAGIC_ENUM_USE_MODULES"] = self.options.use_modules
        tc.cache_variables["MAGIC_ENUM_MODULE_IMPORT_STD"] = self.options.module_import_std
        if self.options.use_modules:
            if self.options.module_import_std:
                tc.cache_variables["CMAKE_CXX_STANDARD"] = "23"
            else:
                tc.cache_variables["CMAKE_CXX_STANDARD"] = "20"
        tc.generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def package(self):
        cmake = CMake(self)
        cmake.install()
        if "0.9.4" <= Version(self.version) <= "0.9.6":
            copy(self, "*", os.path.join(self.package_folder, "include"), os.path.join(self.package_folder, "include", "magic_enum"))
        copy(self, "LICENSE", self.source_folder, os.path.join(self.package_folder, "licenses"))
        # FIXME: remove this once Conan's CMake generator supports C++ modules
        if not self.options.use_modules:
            rmdir(self, os.path.join(self.package_folder, "lib"))
            rmdir(self, os.path.join(self.package_folder, "share"))

    def package_info(self):
        # FIXME: remove this once Conan's CMake generator supports C++ modules
        if self.options.use_modules:
            self.cpp_info.set_property("cmake_find_mode", "none")
            self.cpp_info.builddirs = ["."]
        else:
            self.cpp_info.set_property("cmake_file_name", "magic_enum")
            self.cpp_info.set_property("cmake_target_name", "magic_enum::magic_enum")
            self.cpp_info.set_property("pkg_config_name", "magic_enum")
            self.cpp_info.bindirs = []
            self.cpp_info.libdirs = []
