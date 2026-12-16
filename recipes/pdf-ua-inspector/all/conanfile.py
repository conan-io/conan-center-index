from conan import ConanFile
from conan.tools.cmake import CMake, CMakeToolchain, cmake_layout
from conan.tools.files import copy, get, rmdir
import os

required_conan_version = ">=2.1"


class PdfUaInspectorConan(ConanFile):
    name = "pdf-ua-inspector"
    description = "Zero-dependency C99 byte-buffer auditor for ISO 14289-1 (PDF/UA-1), Matterhorn Protocol 1.1, and Section 508 PDF accessibility checkpoints"
    license = "MIT"
    url = "https://github.com/conan-io/conan-center-index"
    homepage = "https://utilvo.com/pdf-tools/pdf-accessibility-checker"
    topics = ("pdf", "pdf-ua", "accessibility", "iso-14289", "iso-32000", "c99")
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
    languages = ["C"]

    def layout(self):
        cmake_layout(self, src_folder="src")

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)

    def generate(self):
        tc = CMakeToolchain(self)
        tc.cache_variables["PDF_UA_INSPECTOR_BUILD_TESTS"] = False
        tc.generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def package(self):
        copy(self, "LICENSE", self.source_folder, os.path.join(self.package_folder, "licenses"))
        cmake = CMake(self)
        cmake.install()
        rmdir(self, os.path.join(self.package_folder, "lib", "cmake"))

    def package_info(self):
        self.cpp_info.libs = ["pdf_ua_inspector"]
        self.cpp_info.set_property("cmake_file_name", "pdf-ua-inspector")
        self.cpp_info.set_property("cmake_target_name", "pdf-ua-inspector::pdf_ua_inspector")
