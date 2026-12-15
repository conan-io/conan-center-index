import os
from conan import ConanFile
from conan.tools.build import check_min_cppstd
from conan.tools.files import get, rmdir, copy
from conan.tools.cmake import CMakeToolchain, CMake, CMakeDeps, cmake_layout
from conan.tools.scm import Version

required_conan_version = ">=2.10"

class RotorConan(ConanFile):
    name = "rotor"
    description = "Event loop friendly C++ actor micro-framework, supervisable"
    license = "MIT"
    homepage = "https://github.com/basiliscos/cpp-rotor"
    url = "https://github.com/conan-io/conan-center-index"
    topics = ("concurrency", "actor-framework", "actors", "actor-model", "erlang", "supervising", "supervisor")
    package_type = "library"
    settings = "os", "arch", "compiler", "build_type"
    options = {
        "fPIC": [True, False],
        "shared": [True, False],
        "enable_asio": [True, False],
        "enable_thread": [True, False],
        "multithreading": [True, False],  # enables multithreading support
        "enable_ev": [True, False],
        "enable_fltk": [True, False],
    }
    default_options = {
        "fPIC": True,
        "shared": False,
        "enable_asio": False,
        "enable_thread": False,
        "multithreading": True,
        "enable_ev": False,
        "enable_fltk": False,
    }

    def config_options(self):
        if self.settings.os == "Windows":
            del self.options.fPIC

    def configure(self):
        if self.options.shared:
            self.options.rm_safe("fPIC")

    def requirements(self):
        self.requires("boost/[>=1.84.0 <=1.91.0]", transitive_headers=True)
        if self.options.get_safe("enable_ev", False):
            self.requires("libev/4.33")
        if self.options.get_safe("enable_fltk", False):
            self.requires("fltk/[>=1.4 <1.6]")

    def layout(self):
        cmake_layout(self, src_folder="src")

    def generate(self):
        tc = CMakeToolchain(self)
        tc.cache_variables["ROTOR_BUILD_ASIO"] = self.options.enable_asio
        tc.cache_variables["ROTOR_BUILD_THREAD"] = self.options.enable_thread
        tc.cache_variables["ROTOR_BUILD_THREAD_UNSAFE"] = not self.options.multithreading
        tc.cache_variables["ROTOR_BUILD_TESTS"] = False
        tc.cache_variables["ROTOR_BUILD_EV"] = self.options.enable_ev
        tc.cache_variables["ROTOR_BUILD_FLTK"] = self.options.enable_fltk
        tc.generate()
        tc = CMakeDeps(self)
        if Version(self.dependencies["boost"].ref.version) >= "1.89.0":
            tc.set_property("boost::headers", "cmake_target_aliases", ["Boost::system"])
        tc.generate()

    def validate(self):
        check_min_cppstd(self, 17)

    def build_requirements(self):
        self.tool_requires("cmake/[>=3.29]")

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def source(self):
        get(self, **self.conan_data["sources"][self.version],
            destination=self.source_folder, strip_root=True)

    def package(self):
        copy(self, pattern="LICENSE", src=self.source_folder, dst=os.path.join(self.package_folder, "licenses"))
        cmake = CMake(self)
        cmake.install()
        rmdir(self, os.path.join(self.package_folder, "lib", "cmake"))

    def package_info(self):
        self.cpp_info.components["core"].libs = ["rotor"]
        self.cpp_info.components["core"].requires = ["boost::date_time", "boost::headers", "boost::regex"]

        if not self.options.multithreading:
            self.cpp_info.components["core"].defines.append("ROTOR_BUILD_THREAD_UNSAFE")

        if self.options.enable_asio:
            self.cpp_info.components["asio"].libs = ["rotor_asio"]
            self.cpp_info.components["asio"].requires = ["core"]
            if self.settings.os == "Windows":
                self.cpp_info.components["asio"].system_libs = ["ws2_32"]

        if self.options.enable_thread:
            self.cpp_info.components["thread"].libs = ["rotor_thread"]
            self.cpp_info.components["thread"].requires = ["core"]

        if self.options.get_safe("enable_ev", False):
            self.cpp_info.components["ev"].libs = ["rotor_ev"]
            self.cpp_info.components["ev"].requires = ["core", "libev::libev"]

        if self.options.get_safe("enable_fltk", False):
            self.cpp_info.components["fltk"].libs = ["rotor_fltk"]
            self.cpp_info.components["fltk"].requires = ["core", "fltk::fltk"]

        if self.settings.os in ["Linux", "FreeBSD"]:
            self.cpp_info.components["core"].system_libs.append("m")
