import os

from conan import ConanFile
from conan.errors import ConanInvalidConfiguration
from conan.tools.files import copy, get, rm, rmdir
from conan.tools.gnu import Autotools, AutotoolsToolchain, PkgConfigDeps
from conan.tools.layout import basic_layout

required_conan_version = ">=2.0"


class LibassuanConan(ConanFile):
    name = "libassuan"
    description = "Interprocess communication library implementing the Assuan protocol used by GnuPG"
    homepage = "https://gnupg.org/software/libassuan/index.html"
    url = "https://github.com/conan-io/conan-center-index"
    license = "LGPL-2.1-or-later"
    topics = ("assuan", "ipc", "gnupg")
    package_type = "library"
    settings = "os", "arch", "compiler", "build_type"
    options = {"shared": [True, False], "fPIC": [True, False]}
    default_options = {"shared": False, "fPIC": True}

    def configure(self):
        if self.options.shared:
            self.options.rm_safe("fPIC")
        self.settings.rm_safe("compiler.cppstd")
        self.settings.rm_safe("compiler.libcxx")

    def layout(self):
        basic_layout(self, src_folder="src")
        self.folders.generators = os.path.join(self.folders.build, "lib", "pkgconfig")

    def requirements(self):
        self.requires("libgpg-error/1.61", transitive_headers=True)

    def validate(self):
        if self.settings.os != "Linux":
            raise ConanInvalidConfiguration("libgpg-error currently supports only Linux")

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)

    def generate(self):
        # configure looks for gpg-error.pc relative to the gpgrt-config script.
        PkgConfigDeps(self).generate()
        bindir = os.path.join(self.build_folder, "bin")
        copy(self, "gpgrt-config", self.dependencies["libgpg-error"].cpp_info.bindirs[0], bindir)
        tc = AutotoolsToolchain(self)
        tc.configure_args.extend([
            f"GPGRT_CONFIG={os.path.join(bindir, 'gpgrt-config')}",
            "--disable-doc",
            "--disable-dependency-tracking",
        ])
        if self.options.get_safe("fPIC", True):
            tc.configure_args.append("--with-pic")
        tc.generate()

    def build(self):
        autotools = Autotools(self)
        autotools.configure()
        autotools.make()

    def package(self):
        copy(self, "COPYING.LIB", self.source_folder, os.path.join(self.package_folder, "licenses"))
        Autotools(self).install()
        rm(self, "*.la", os.path.join(self.package_folder, "lib"))
        for folder in ("bin", "share", "lib/pkgconfig"):
            rmdir(self, os.path.join(self.package_folder, folder))

    def package_info(self):
        self.cpp_info.libs = ["assuan"]
