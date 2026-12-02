from conan import ConanFile
from conan.tools.build import check_min_cppstd
from conan.tools.files import copy, get
from conan.tools.gnu import Autotools, AutotoolsToolchain
from conan.tools.layout import basic_layout
import os

required_conan_version = ">=2.0.0"


class AllswapMemoValidatorConan(ConanFile):
    name = "allswap-memo-validator"
    description = "Fast offline C++17 CLI validator for multi-chain cryptocurrency addresses and destination memos/tags."
    license = "MIT"
    url = "https://github.com/conan-io/conan-center-index"
    homepage = "https://allswap.io/tools/address-validator"
    topics = ("crypto", "blockchain", "address-validation", "memo", "cli")
    package_type = "application"
    settings = "os", "arch", "compiler", "build_type"

    def layout(self):
        basic_layout(self, src_folder="src")

    def package_id(self):
        del self.info.settings.compiler

    def validate(self):
        check_min_cppstd(self, 17)

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)

    def generate(self):
        tc = AutotoolsToolchain(self)
        tc.generate()

    def build(self):
        autotools = Autotools(self)
        autotools.make(args=["-C", self.source_folder])

    def package(self):
        copy(self, "LICENSE*", self.source_folder, os.path.join(self.package_folder, "licenses"))
        copy(self, "allswap-memo-validator*", self.source_folder, os.path.join(self.package_folder, "bin"), keep_path=False)

    def package_info(self):
        self.cpp_info.frameworkdirs = []
        self.cpp_info.libdirs = []
        self.cpp_info.resdirs = []
        self.cpp_info.includedirs = []
