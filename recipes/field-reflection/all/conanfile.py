from conan import ConanFile
from conan.errors import ConanInvalidConfiguration
from conan.tools.build import check_min_cppstd
from conan.tools.files import copy, get
from conan.tools.layout import basic_layout
from conan.tools.microsoft import is_msvc
from conan.tools.scm import Version
import os

required_conan_version = ">=2.0"


class FieldReflectionConan(ConanFile):
    name = "field-reflection"
    description = "Compile-time reflection of aggregate fields and enumerators in C++20"
    license = "MIT"
    url = "https://github.com/conan-io/conan-center-index"
    homepage = "https://github.com/yosh-matsuda/field-reflection"
    topics = ("cpp20", "reflection", "static-reflection", "header-only")
    package_type = "header-library"
    settings = "os", "arch", "compiler", "build_type"
    no_copy_source = True

    def layout(self):
        basic_layout(self, src_folder="src")

    def package_id(self):
        self.info.clear()

    def validate(self):
        check_min_cppstd(self, 20)
        compiler = self.settings.compiler
        minimum = {"gcc": "11", "clang": "15", "msvc": "193"}.get(str(compiler))
        if minimum and Version(compiler.version) < minimum:
            raise ConanInvalidConfiguration(f"{self.ref} requires {compiler} {minimum} or later")
        update = self.settings.get_safe("compiler.update")
        if compiler == "msvc" and compiler.version == "193" and update is not None and int(update) < 7:
            raise ConanInvalidConfiguration(f"{self.ref} requires MSVC 19.37 or later")

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)

    def build(self):
        pass

    def package(self):
        copy(self, "LICENSE", self.source_folder, os.path.join(self.package_folder, "licenses"))
        copy(self, "field_reflection.hpp", os.path.join(self.source_folder, "include"), os.path.join(self.package_folder, "include"))

    def package_info(self):
        self.cpp_info.set_property("cmake_file_name", "field_reflection")
        self.cpp_info.set_property("cmake_target_name", "field_reflection::field_reflection")
        self.cpp_info.bindirs = []
        self.cpp_info.libdirs = []
        if is_msvc(self):
            self.cpp_info.cxxflags.append("/Zc:preprocessor")
