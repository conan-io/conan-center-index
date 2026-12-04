import os

from conan import ConanFile
from conan.tools.cmake import CMake, CMakeDeps, CMakeToolchain, cmake_layout
from conan.tools.files import copy, get, rmdir, replace_in_file

required_conan_version = ">=2.1"


class HiGHSConan(ConanFile):
    name = "highs"
    description = "high performance serial and parallel solver for large scale sparse linear optimization problems"
    license = "MIT"
    url = "https://github.com/conan-io/conan-center-index"
    homepage = "https://www.highs.dev/"
    topics = ("simplex", "interior point", "solver", "linear", "programming")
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

    def config_options(self):
        if self.settings.os == "Windows":
            del self.options.fPIC

    def configure(self):
        if self.options.shared:
            self.options.rm_safe("fPIC")

    def layout(self):
        cmake_layout(self, src_folder="src")

    def requirements(self):
        self.requires("zlib/[>=1.2.11 <2]")

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)
        replace_in_file(self, os.path.join(self.source_folder, "CMakeLists.txt"),
                        "set(CMAKE_CXX_STANDARD ", "## set(CMAKE_CXX_STANDARD ")

    def generate(self):
        tc = CMakeToolchain(self)
        tc.variables["FAST_BUILD"] = True
        tc.variables["BUILD_TESTING"] = False
        tc.variables["PYTHON"] = False
        tc.variables["FORTRAN"] = False
        tc.variables["CSHARP"] = False
        tc.variables["EXP"] = False
        tc.variables["BUILD_EXAMPLES"] = False
        tc.variables["JULIA"] = False
        tc.generate()
        deps = CMakeDeps(self)
        deps.generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def package(self):
        copy(self, "LICENSE*", src=self.source_folder, dst=os.path.join(self.package_folder, "licenses"))
        cmake = CMake(self)
        cmake.install()
        rmdir(self, os.path.join(self.package_folder, "lib", "cmake"))
        rmdir(self, os.path.join(self.package_folder, "lib", "pkgconfig"))
        rmdir(self, os.path.join(self.package_folder, "share"))

    def package_info(self):
        self.cpp_info.set_property("cmake_file_name", "highs")
        self.cpp_info.set_property("cmake_target_name", "none")
        self.cpp_info.set_property("pkg_config_name", "none")
        self.cpp_info.components["highs"].set_property("pkg_config_name", "highs")
        self.cpp_info.components["highs"].set_property("cmake_target_name", "highs::highs")
        self.cpp_info.components["highs"].libs = ["highs"]
        self.cpp_info.components["highs"].includedirs.append(os.path.join("include", "highs"))
        self.cpp_info.components["highs"].requires = ["zlib::zlib"]
        if self.settings.os in ["Linux", "FreeBSD"]:
            self.cpp_info.components["highs"].system_libs.extend(["m", "pthread"])
        if self.settings.os == "Linux":
            # dlopen() for highs_extras; upstream links ${CMAKE_DL_LIBS}
            self.cpp_info.components["highs"].system_libs.append("dl")
        self.cpp_info.components["extra"].libs = ["highs_extras"]
        self.cpp_info.components["extra"].type = "shared-library"
        self.cpp_info.components["extra"].set_property("cmake_target_name", "highs::highs_extras")
