from conan import ConanFile
from conan.errors import ConanInvalidConfiguration
from conan.tools.apple import fix_apple_shared_install_name
from conan.tools.build import cross_building
from conan.tools.cmake import CMake, CMakeDeps, CMakeToolchain
from conan.tools.env import VirtualBuildEnv, VirtualRunEnv
from conan.tools.files import apply_conandata_patches, copy, export_conandata_patches, get, rm, rmdir, rename
from conan.tools.gnu import Autotools, AutotoolsDeps, AutotoolsToolchain
from conan.tools.layout import basic_layout
from conan.tools.microsoft import is_msvc, unix_path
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

    def export_sources(self):
        export_conandata_patches(self)

    @property
    def _use_cmake(self):
        return self.settings.os == "Windows"

    @property
    def _file_compiler(self):
        bindir = self.dependencies.build[self.name].cpp_info.bindirs[0]
        program = "file.exe" if self.settings_build.os == "Windows" else "file"
        return os.path.join(bindir, program)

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
        if not self._use_cmake:
            if self.settings_build.os == "Windows":
                self.win_bash = True
                if not self.conf.get("tools.microsoft.bash:path", check_type=str):
                    self.tool_requires("msys2/cci.latest")
            self.tool_requires("libtool/2.4.7")
        if cross_building(self):
            self.tool_requires(str(self.ref))

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)
        apply_conandata_patches(self)

    def generate(self):
        env = VirtualBuildEnv(self)
        env.generate()
        if not cross_building(self):
            env = VirtualRunEnv(self)
            env.generate(scope="build")
        if self._use_cmake:
            CMakeDeps(self).generate()
            tc = CMakeToolchain(self)
            tc.variables["FILE_MAGIC_INSTALL_DIR"] = "res"
            if cross_building(self):
                tc.variables["FILE_COMPILE"] = self._file_compiler.replace("\\", "/")
            tc.generate()
            return
        # configure's --enable-* switches are booleans. Supply host paths through the build flags.
        AutotoolsDeps(self).generate()
        tc = AutotoolsToolchain(self)
        tc.configure_args.extend(["--enable-bzlib", "--enable-xzlib", "--enable-zlib",
                                  "--enable-zstdlib", "--disable-lzlib"])
        if cross_building(self):
            tc.make_args.append(f"FILE_COMPILE={unix_path(self, self._file_compiler)}")
        tc.generate()

    def build(self):
        if self._use_cmake:
            cmake = CMake(self)
            cmake.configure(build_script_folder=os.path.join(self.source_folder, "msvc"))
            cmake.build()
            return
        autotools = Autotools(self)
        autotools.autoreconf()
        autotools.configure()
        autotools.make()

    def package(self):
        copy(self, "COPYING", dst=os.path.join(self.package_folder, "licenses"), src=self.source_folder)
        if self._use_cmake:
            CMake(self).install()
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
