from conan import ConanFile
from conan.errors import ConanInvalidConfiguration
from conan.tools.cmake import CMake, CMakeToolchain, cmake_layout
from conan.tools.files import copy, get, mkdir, rename, replace_in_file, rmdir
import os

required_conan_version = ">=2.1"


class LibkqueueConan(ConanFile):
    name = "libkqueue"
    description = "kqueue(2) compatibility library"
    license = ("ISC", "BSD-2-Clause")
    topics = ("kqueue", "kevent", "event-notification")
    homepage = "https://github.com/mheily/libkqueue"
    url = "https://github.com/conan-io/conan-center-index"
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
        self.settings.rm_safe("compiler.cppstd")
        self.settings.rm_safe("compiler.libcxx")

    def layout(self):
        cmake_layout(self, src_folder="src")

    def validate(self):
        if self.settings.os not in ["Linux", "Windows"]:
            raise ConanInvalidConfiguration(f"{self.ref} does not support {self.settings.os}")

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)
        # The kqueue target only exists when ENABLE_SHARED=ON
        replace_in_file(self, os.path.join(self.source_folder, "CMakeLists.txt"),
                        "if(WIN32)\n  target_link_libraries(kqueue PRIVATE ws2_32)",
                        "if(WIN32 AND ENABLE_SHARED)\n  target_link_libraries(kqueue PRIVATE ws2_32)")

    def generate(self):
        tc = CMakeToolchain(self)
        tc.cache_variables["ENABLE_SHARED"] = bool(self.options.shared)
        tc.cache_variables["ENABLE_STATIC"] = not self.options.shared
        tc.generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def package(self):
        copy(self, "LICENSE", src=self.source_folder, dst=os.path.join(self.package_folder, "licenses"))
        cmake = CMake(self)
        cmake.install()
        rmdir(self, os.path.join(self.package_folder, "lib", "pkgconfig"))
        rmdir(self, os.path.join(self.package_folder, "share"))
        if self.settings.os == "Windows" and self.options.shared:
            mkdir(self, os.path.join(self.package_folder, "bin"))
            rename(self, os.path.join(self.package_folder, "lib", "kqueue.dll"),
                   os.path.join(self.package_folder, "bin", "kqueue.dll"))

    def package_info(self):
        self.cpp_info.includedirs = [os.path.join("include", "kqueue")]
        if self.settings.os == "Windows" and not self.options.shared:
            self.cpp_info.libs = ["kqueue_static"]
        else:
            self.cpp_info.libs = ["kqueue"]
        if self.settings.os == "Windows":
            self.cpp_info.system_libs.append("ws2_32")
        elif self.settings.os == "Linux":
            self.cpp_info.system_libs.append("pthread")
