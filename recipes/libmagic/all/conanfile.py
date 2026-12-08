from conan import ConanFile
from conan.errors import ConanInvalidConfiguration
from conan.tools.apple import fix_apple_shared_install_name
from conan.tools.build import cross_building
from conan.tools.cmake import CMake, CMakeDeps, CMakeToolchain
from conan.tools.env import VirtualBuildEnv, VirtualRunEnv
from conan.tools.files import copy, get, rm, rmdir, rename, replace_in_file
from conan.tools.gnu import Autotools, AutotoolsToolchain
from conan.tools.layout import basic_layout
from conan.tools.microsoft import is_msvc
import os

required_conan_version = ">=1.52.0"

class LibmagicConan(ConanFile):
    name = "libmagic"
    description = "Magic number recognition library - detect files with data in particular fixed formats."
    license = "DocumentRef-COPYING:LicenseRef-BSD-2-Clause-File"  # Modified BSD 2-Clause that states no restrictions on US export
    homepage = "https://www.darwinsys.com/file/"
    url = "https://github.com/conan-io/conan-center-index"
    topics = "file", "format", "magic"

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

    exports_sources = "windows/*"

    def config_options(self):
        if self.settings.os == "Windows":
            del self.options.fPIC

    def configure(self):
        if self.options.shared:
            self.options.rm_safe("fPIC")
        self.settings.rm_safe("compiler.libcxx")
        self.settings.rm_safe("compiler.cppstd")

    def layout(self):
        basic_layout(self, src_folder="src")

    def requirements(self):
        if self.settings.os == "Windows":
            self.requires("tre/cci.20230717")
            self.requires("dirent/1.24")
            return
        self.requires("bzip2/1.0.8")
        self.requires("xz_utils/[>=5.4.5 <6]")
        self.requires("zlib/[>=1.2.11 <2]")
        self.requires("zstd/[^1.5]")
        # TODO: Add lzlib recipe
        # self.requires("lzlib/1.13")

    def validate(self):
        if self.settings.os == "Windows" and not is_msvc(self):
            raise ConanInvalidConfiguration("The native Windows build requires MSVC")

    def build_requirements(self):
        if self.settings.os != "Windows":
            self.tool_requires("libtool/2.4.7")
        if cross_building(self):
            self.tool_requires(str(self.ref))

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)
        # UCRT timespec uses time_t. The legacy Winsock timeval has 32-bit seconds.
        replace_in_file(self, os.path.join(self.source_folder, "src", "cdf.h"),
                        "#ifdef WIN32\n#include <winsock2.h>",
                        "#if defined(WIN32) && !defined(_MSC_VER)\n#include <winsock2.h>")

    def generate(self):
        env = VirtualBuildEnv(self)
        env.generate()
        if not cross_building(self):
            env = VirtualRunEnv(self)
            env.generate(scope="build")
        if self.settings.os == "Windows":
            CMakeDeps(self).generate()
            tc = CMakeToolchain(self)
            tc.variables["FILE_VERSION"] = str(self.version)
            tc.generate()
            return
        tc = AutotoolsToolchain(self)
        # Set from 'auto' to explicitly enabled
        tc.configure_args.append(f"--enable-bzlib={self.dependencies['bzip2'].package_folder}")
        tc.configure_args.append(f"--enable-xzlib={self.dependencies['xz_utils'].package_folder}")
        tc.configure_args.append(f"--enable-zlib={self.dependencies['zlib'].package_folder}")
        tc.configure_args.append(f"--enable-zstdlib={self.dependencies['zstd'].package_folder}")
        tc.configure_args.append(f"--disable-lzlib")
        tc.generate()

    def build(self):
        if self.settings.os == "Windows":
            cmake = CMake(self)
            cmake.configure(build_script_folder=os.path.join(self.source_folder, os.pardir, "windows"))
            cmake.build()
            return
        autotools = Autotools(self)
        autotools.autoreconf()
        autotools.configure()
        autotools.make()

    def package(self):
        copy(self, "COPYING", dst=os.path.join(self.package_folder, "licenses"), src=self.source_folder)
        if self.settings.os == "Windows":
            CMake(self).install()
            # Use the build-context file when the target executable cannot run here.
            if cross_building(self):
                bindir = self.dependencies.build[self.name].cpp_info.bindirs[0]
                suffix = ".exe" if self.settings_build.os == "Windows" else ""
                compiler = os.path.join(bindir, "file" + suffix)
            else:
                compiler = os.path.join(self.package_folder, "bin", "file.exe")
            magic_dir = os.path.join(self.source_folder, "magic")
            work = os.path.join(self.build_folder, "compile-db")
            rules = os.path.join(work, "magic")
            copy(self, "*", src=os.path.join(magic_dir, "Magdir"), dst=rules)
            for fragment in ("Header", "Localstuff"):
                copy(self, fragment, src=magic_dir, dst=rules, keep_path=False)
            self.run(f'"{compiler}" -C -m magic', cwd=work, env="conanbuild")
            copy(self, "magic.mgc", src=work, dst=os.path.join(self.package_folder, "res"), keep_path=False)
            return
        autotools = Autotools(self)
        autotools.install()
        fix_apple_shared_install_name(self)
        rename(self, os.path.join(self.package_folder, "share", "misc"),
               os.path.join(self.package_folder, "res"))
        rm(self, "*.la", os.path.join(self.package_folder, "lib"))
        rmdir(self, os.path.join(self.package_folder, "lib", "pkgconfig"))
        rmdir(self, os.path.join(self.package_folder, "share"))

    def package_info(self):
        self.cpp_info.set_property("pkg_config_name",  "libmagic")
        self.cpp_info.libs = ["magic"]
        self.runenv_info.define_path("MAGIC", os.path.join(self.package_folder, "res", "magic.mgc"))
        if self.settings.os == "Windows":
            self.cpp_info.system_libs = ["shlwapi"]
        elif self.settings.os in ["Linux", "FreeBSD"]:
            self.cpp_info.system_libs.append("m")
