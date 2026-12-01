from conan import ConanFile
from conan.tools.build import check_min_cppstd
from conan.tools.files import copy, get
from conan.tools.layout import basic_layout
import os

required_conan_version = ">=2.0"


class MultichainAddressValidatorConan(ConanFile):
    name = "multichain-address-validator"
    description = "Zero-dependency header-only C++17 validator for cryptocurrency addresses, mandatory memos/destination tags, and address-poisoning detection."
    license = "MIT"
    url = "https://github.com/conan-io/conan-center-index"
    homepage = "https://allswap.io/tools/address-validator"
    topics = ("crypto", "blockchain", "address-validator", "destination-tag", "header-only")
    package_type = "header-library"
    settings = "os", "arch", "compiler", "build_type"
    no_copy_source = True

    def layout(self):
        basic_layout(self, src_folder="src")

    def package_id(self):
        self.info.clear()

    def validate(self):
        check_min_cppstd(self, 17)

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)

    def package(self):
        copy(self, "LICENSE", src=self.source_folder, dst=os.path.join(self.package_folder, "licenses"))
        copy(self, "*", src=os.path.join(self.source_folder, "include"), dst=os.path.join(self.package_folder, "include"))

    def package_info(self):
        self.cpp_info.bindirs = []
        self.cpp_info.libdirs = []
        self.cpp_info.set_property("cmake_file_name", "multichain-address-validator")
        self.cpp_info.set_property("cmake_target_name", "multichain-address-validator::multichain-address-validator")
