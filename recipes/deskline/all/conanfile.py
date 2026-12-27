import os

from conan import ConanFile
from conan.tools.build import check_min_cppstd
from conan.tools.cmake import CMake, CMakeDeps, CMakeToolchain, cmake_layout
from conan.tools.files import copy, get


class DesklineConan(ConanFile):
    name = "deskline"
    package_type = "header-library"
    license = "MIT"
    url = "https://github.com/conan-io/conan-center-index"
    homepage = "https://deskline.dev"
    description = (
        "C++ SDK for the Deskline unified API across business tool "
        "connectors, with Vault sessions, dispatch, records, reports, "
        "webhooks, and a change feed."
    )
    topics = ("deskline", "unified-api", "sdk", "rest", "webhooks")
    settings = "os", "compiler", "build_type", "arch"
    no_copy_source = True

    def requirements(self):
        self.requires("libcurl/[>=7.78 <9]", transitive_headers=True, transitive_libs=True)
        self.requires("nlohmann_json/3.12.0", transitive_headers=True)
        self.requires("openssl/[>=3 <4]", transitive_headers=True, transitive_libs=True)

    def validate(self):
        check_min_cppstd(self, 17)

    def package_id(self):
        self.info.clear()

    def layout(self):
        cmake_layout(self, src_folder="src")

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)

    def generate(self):
        deps = CMakeDeps(self)
        deps.generate()
        toolchain = CMakeToolchain(self)
        toolchain.cache_variables["DESKLINE_BUILD_TESTS"] = False
        toolchain.cache_variables["DESKLINE_BUILD_EXAMPLES"] = False
        toolchain.generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def package(self):
        copy(
            self,
            "LICENSE",
            src=self.source_folder,
            dst=os.path.join(self.package_folder, "licenses"),
        )
        copy(
            self,
            "*.hpp",
            src=os.path.join(self.source_folder, "include"),
            dst=os.path.join(self.package_folder, "include"),
        )

    def package_info(self):
        self.cpp_info.set_property("cmake_file_name", "deskline")
        self.cpp_info.set_property("cmake_target_name", "deskline::deskline")
        self.cpp_info.bindirs = []
        self.cpp_info.libdirs = []
        self.cpp_info.requires = [
            "libcurl::libcurl",
            "nlohmann_json::nlohmann_json",
            "openssl::crypto",
        ]
