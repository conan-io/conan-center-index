import os
import textwrap
from conan import ConanFile
from conan.tools.build import check_min_cppstd
from conan.tools.cmake import CMake, CMakeDeps, CMakeToolchain, cmake_layout
from conan.tools.files import copy, get, rmdir, save


required_conan_version = ">=2.1"

class MatplotPlusPlusConan(ConanFile):
    name = "matplotplusplus"
    description = "Matplot++: A C++ Graphics Library for Data Visualization"
    license = "MIT"
    url = "https://github.com/alandefreitas/matplotplusplus"
    homepage = "https://alandefreitas.github.io/matplotplusplus/"
    topics = ("graphics", "plotting", "visualization", "charts", "gnuplot")
    package_type = "library"
    settings = "os", "arch", "compiler", "build_type"
    options = {
        "shared": [True, False],
        "fPIC": [True, False],
    }
    default_options = {
        "shared": False,
        "fPIC": True,
        # Enable these formats to avoid linker errors when linking matplot++
        "cimg/*:enable_png": True,
        "cimg/*:enable_tiff": True,
        # Enable fftw threads since matplot++ expects it
        "fftw/*:threads": True,
    }
    implements = ["auto_shared_fpic"]

    def layout(self):
        cmake_layout(self, src_folder="src")

    def requirements(self):
        self.requires("nodesoup/cci.20200905")
        self.requires("cimg/[~3.3.2]")
        self.requires("fftw/3.3.10")

    def validate(self):
        check_min_cppstd(self, 17)

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)

    def generate(self):
        tc = CMakeToolchain(self)
        tc.variables["MATPLOTPP_BUILD_EXAMPLES"] = False
        tc.variables["MATPLOTPP_WITH_SYSTEM_NODESOUP"] = True
        tc.variables["MATPLOTPP_WITH_SYSTEM_CIMG"] = True
        tc.variables["MATPLOTPP_WITH_OPENCV"] = False
        tc.variables["MATPLOTPP_BUILD_WITH_SANITIZERS"] = False
        tc.generate()

        deps = CMakeDeps(self)
        deps.generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def package(self):
        copy(self, "LICENSE", src=self.source_folder, dst=os.path.join(self.package_folder, "licenses"))
        cmake = CMake(self)
        cmake.install()
        rmdir(self, os.path.join(self.package_folder, "lib", "cmake"))

    def package_info(self):
        self.cpp_info.set_property("cmake_file_name", "Matplot++")

        # Main matplot component
        self.cpp_info.components["matplot"].set_property("cmake_target_name", "Matplot++::matplot")
        self.cpp_info.components["matplot"].libs = ["matplot"]
        self.cpp_info.components["matplot"].requires = ["nodesoup::nodesoup", "cimg::cimg", "fftw::fftw"]

        self.output.info("matplotplusplus requires gnuplot (>= 5.2.6) installed on PATH at runtime for rendering.")
