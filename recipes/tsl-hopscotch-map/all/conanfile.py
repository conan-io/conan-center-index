from conan import ConanFile
from conan.tools.build import check_min_cppstd
from conan.tools.cmake import CMake, CMakeToolchain, cmake_layout
from conan.tools.files import copy, get, rmdir
import os

required_conan_version = ">2.1"


class TslHopscotchMapConan(ConanFile):
    name = "tsl-hopscotch-map"
    license = "MIT"
    description = "C++ implementation of a fast hash map and hash set using hopscotch hashing"
    topics = ("structure", "hash map", "hash set", "header-only")
    url = "https://github.com/conan-io/conan-center-index"
    homepage = "https://github.com/Tessil/hopscotch-map"
    package_type = "header-library"
    settings = "os", "arch", "compiler", "build_type"

    def layout(self):
        cmake_layout(self, src_folder="src")

    def package_id(self):
        self.info.clear()

    def validate(self):
        check_min_cppstd(self, 17)

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)

    def generate(self):
        tc = CMakeToolchain(self)
        tc.generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def package(self):
        copy(self, "LICENSE", src=self.source_folder, dst=os.path.join(self.package_folder, "licenses"))
        cmake = CMake(self)
        cmake.install()
        rmdir(self, os.path.join(self.package_folder, "lib"))
        rmdir(self, os.path.join(self.package_folder, "share"))

    def package_info(self):
        self.cpp_info.set_property("cmake_file_name", "tsl-hopscotch-map")
        self.cpp_info.set_property("cmake_target_name", "tsl::hopscotch_map")
        self.cpp_info.bindirs = []
        self.cpp_info.libdirs = []

        #TODO: review why we need a component
        self.cpp_info.components["hopscotch_map"].set_property("cmake_target_name", "tsl::hopscotch_map")
        self.cpp_info.components["hopscotch_map"].bindirs = []
        self.cpp_info.components["hopscotch_map"].libdirs = []
