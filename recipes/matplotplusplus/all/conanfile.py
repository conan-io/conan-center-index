import os
from conan import ConanFile
from conan.tools.build import check_min_cppstd
from conan.tools.cmake import CMake, CMakeDeps, CMakeToolchain, cmake_layout
from conan.tools.files import copy, get, rmdir


required_conan_version = ">=2.1"


class MatplotPlusPlusConan(ConanFile):
    name = "matplotplusplus"
    description = "Matplot++: A C++ Graphics Library for Data Visualization"
    license = "MIT"
    url = "https://github.com/conan-io/conan-center-index"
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
    }
    implements = ["auto_shared_fpic"]

    def layout(self):
        cmake_layout(self, src_folder="src")

    def requirements(self):
        self.requires("cimg/[~3.3.2]")
        self.requires("libjpeg/[>=9e]")
        self.requires("libtiff/[>=4.6.0 <5]")
        self.requires("zlib/[>=1.2.11 <2]")
        self.requires("libpng/[>=1.6 <2]")

    def validate(self):
        check_min_cppstd(self, 17)

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)

    def generate(self):
        tc = CMakeToolchain(self)
        tc.cache_variables["MATPLOTPP_BUILD_EXAMPLES"] = False
        tc.cache_variables["MATPLOTPP_WITH_SYSTEM_CIMG"] = True
        tc.cache_variables["MATPLOTPP_WITH_OPENCV"] = False
        tc.cache_variables["MATPLOTPP_BUILD_WITH_SANITIZERS"] = False
        tc.cache_variables["MATPLOTPP_BUILD_WITH_PEDANTIC_WARNINGS"] = False
        # INFO: Optional CImg plugins that upstream auto-detects and may consume from system
        tc.cache_variables["CMAKE_DISABLE_FIND_PACKAGE_FFTW"] = True
        tc.cache_variables["CMAKE_DISABLE_FIND_PACKAGE_LAPACK"] = True
        tc.cache_variables["CMAKE_DISABLE_FIND_PACKAGE_BLAS"] = True
        tc.cache_variables["CMAKE_DISABLE_FIND_PACKAGE_OpenCV"] = True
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

        self.cpp_info.components["cimg"].set_property("cmake_target_name", "Matplot++::cimg")
        self.cpp_info.components["cimg"].libdirs = []
        self.cpp_info.components["cimg"].bindirs = []
        self.cpp_info.components["cimg"].defines = ["cimg_use_jpeg", "cimg_use_tiff", "cimg_use_zlib", "cimg_use_png"]
        self.cpp_info.components["cimg"].requires = ["cimg::cimg", "libjpeg::libjpeg", "libtiff::libtiff", "zlib::zlib", "libpng::libpng"]
        if self.settings.os == "Windows":
            self.cpp_info.components["cimg"].defines.append("cimg_display=2")
            self.cpp_info.components["cimg"].system_libs = ["gdi32"]
        else:
            self.cpp_info.components["cimg"].defines.append("cimg_display=0")
            if self.settings.os in ["Linux", "FreeBSD"]:
                self.cpp_info.components["cimg"].system_libs = ["pthread"]

        self.cpp_info.components["matplot"].set_property("cmake_target_name", "Matplot++::matplot")
        self.cpp_info.components["matplot"].libs = ["matplot"]
        self.cpp_info.components["matplot"].defines = ["MATPLOT_BUILD_HIGH_RESOLUTION_WORLD_MAP"]
        self.cpp_info.components["matplot"].requires = ["cimg"]

        if not self.options.shared:
            # INFO: The vendored nodesoup is only installed for static builds
            self.cpp_info.components["nodesoup"].set_property("cmake_target_name", "Matplot++::nodesoup")
            self.cpp_info.components["nodesoup"].libs = ["nodesoup"]
            self.cpp_info.components["nodesoup"].libdirs = [os.path.join("lib", "Matplot++")]
            self.cpp_info.components["nodesoup"].includedirs = []
            self.cpp_info.components["nodesoup"].bindirs = []
            self.cpp_info.components["matplot"].requires.append("nodesoup")

        self.output.info("matplotplusplus requires gnuplot (>= 5.2.6) installed on PATH at runtime for rendering.")
