from conan import ConanFile
from conan.tools.build import check_min_cppstd
from conan.tools.cmake import CMake, CMakeToolchain, cmake_layout
from conan.tools.files import copy, get, replace_in_file, rm, rmdir
import os

required_conan_version = ">=2.0.9"


class TrngConan(ConanFile):
    name = "trng"
    description = "Tina's Random Number Generator Library (TRNG) for sequential and parallel Monte Carlo simulations."
    license = "BSD-3-Clause"
    url = "https://github.com/conan-io/conan-center-index"
    homepage = "https://www.numbercrunch.de/trng"
    topics = ("random", "random-number-generator", "prng", "monte-carlo", "parallel")

    package_type = "library"
    settings = "os", "arch", "compiler", "build_type"
    options = {
        "shared": [True, False],
        "fPIC": [True, False],
    }
    default_options = {
        "shared": False,
        "fPIC": True,
    }

    implements = ["auto_shared_fpic"]

    def layout(self):
        cmake_layout(self, src_folder="src")

    def build_requirements(self):
        self.tool_requires("cmake/[>=3.30 <5]")

    def validate(self):
        check_min_cppstd(self, 11)

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)
        cmakelists = os.path.join(self.source_folder, "CMakeLists.txt")
        replace_in_file(self, cmakelists, "set(CMAKE_CXX_STANDARD 11)", "", strict=False)
        replace_in_file(self, cmakelists, "set(CMAKE_CXX_EXTENSIONS OFF)", "", strict=False)

    def generate(self):
        tc = CMakeToolchain(self)
        tc.cache_variables["TRNG_ENABLE_TESTS"] = False
        tc.cache_variables["TRNG_ENABLE_EXAMPLES"] = False
        tc.generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def package(self):
        copy(self, "COPYING", src=self.source_folder, dst=os.path.join(self.package_folder, "licenses"))
        cmake = CMake(self)
        cmake.install()
        rmdir(self, os.path.join(self.package_folder, "lib", "cmake"))
        rm(self, "*.pdb", self.package_folder, recursive=True)
        # Upstream installs the Windows DLL into lib/
        copy(self, "*.dll", src=os.path.join(self.package_folder, "lib"), dst=os.path.join(self.package_folder, "bin"))
        rm(self, "*.dll", os.path.join(self.package_folder, "lib"))

    def package_info(self):
        self.cpp_info.libs = ["trng4"]
        self.cpp_info.set_property("cmake_file_name", "trng4")
        self.cpp_info.set_property("cmake_target_name", "trng4::trng4")
        self.cpp_info.set_property("pkg_config_name", "trng4")

        if self.settings.os in ["Linux", "FreeBSD"]:
            self.cpp_info.system_libs.append("m")
