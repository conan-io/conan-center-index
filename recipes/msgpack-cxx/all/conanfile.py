from conan import ConanFile
from conan.tools.cmake import CMake, CMakeDeps, CMakeToolchain, cmake_layout
from conan.tools.files import copy, get, rmdir
import os

required_conan_version = ">=2.15"


class MsgpackCXXConan(ConanFile):
    name = "msgpack-cxx"
    description = "The official C++ library for MessagePack"
    license = "BSL-1.0"
    url = "https://github.com/conan-io/conan-center-index"
    homepage = "https://github.com/msgpack/msgpack-c"
    topics = ("msgpack", "message-pack", "serialization", "header-only")
    package_type = "header-library"
    settings = "os", "arch", "compiler", "build_type"
    options = {
        "use_boost": [True, False],
    }
    default_options = {
        "use_boost": True,
    }

    def layout(self):
        cmake_layout(self, src_folder="src")

    def requirements(self):
        if self.options.use_boost:
            self.requires("boost/[>=1.53 <2]")

    def package_id(self):
        self.info.clear()

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)

    def generate(self):
        tc = CMakeToolchain(self)
        tc.cache_variables["MSGPACK_USE_BOOST"] = bool(self.options.use_boost)
        tc.cache_variables["MSGPACK_BUILD_DOCS"] = False
        tc.cache_variables["MSGPACK_BUILD_TESTS"] = False
        tc.cache_variables["MSGPACK_BUILD_EXAMPLES"] = False
        tc.generate()
        deps = CMakeDeps(self)
        deps.generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure()

    def package(self):
        copy(self, "LICENSE_1_0.txt", src=self.source_folder, dst=os.path.join(self.package_folder, "licenses"))
        cmake = CMake(self)
        cmake.install()
        # Conan generates its own CMake config files for consumers
        rmdir(self, os.path.join(self.package_folder, "lib"))

    def package_info(self):
        self.cpp_info.set_property("cmake_file_name", "msgpack-cxx")
        self.cpp_info.set_property("cmake_target_name", "msgpack-cxx")
        self.cpp_info.bindirs = []
        self.cpp_info.libdirs = []
        # Upstream's default API version, set on the exported CMake target
        self.cpp_info.defines.append("MSGPACK_DEFAULT_API_VERSION=3")
        if self.options.use_boost:
            self.cpp_info.requires.append("boost::headers")
        else:
            self.cpp_info.defines.append("MSGPACK_NO_BOOST")
