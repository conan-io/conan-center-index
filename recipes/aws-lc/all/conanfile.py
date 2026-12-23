from conan import ConanFile
from conan.tools.cmake import CMake, CMakeToolchain, cmake_layout
from conan.tools.files import copy, get, rmdir, save
import os
import textwrap

required_conan_version = ">=2.0.9"


class AwsLcConan(ConanFile):
    name = "aws-lc"
    description = ("AWS-LC is a general-purpose cryptographic library maintained by AWS, "
                   "forked from BoringSSL and OpenSSL. It is a drop-in replacement for "
                   "most OpenSSL consumers (libcrypto / libssl).")
    license = ("Apache-2.0", "ISC", "OpenSSL", "MIT", "BSD-3-Clause")
    homepage = "https://github.com/aws/aws-lc"
    url = "https://github.com/aws/aws-lc"
    topics = ("openssl", "boringssl", "ssl", "tls", "crypto")
    package_type = "library"
    provides = "openssl"
    settings = "os", "arch", "compiler", "build_type"
    options = {
        "shared": [True, False],
        "fPIC": [True, False],
        "build_libssl": [True, False],
        "build_tool": [True, False],
        "no_asm": [True, False],
    }
    default_options = {
        "shared": False,
        "fPIC": True,
        "build_libssl": True,
        "build_tool": False,
        "no_asm": False,
    }

    implements = ["auto_shared_fpic"]

    def configure(self):
        # AWS-LC is C (plus a little C++ in tests/tools); the C++ runtime
        # is not part of the public ABI.
        self.settings.rm_safe("compiler.libcxx")
        self.settings.rm_safe("compiler.cppstd")

    def layout(self):
        cmake_layout(self, src_folder="src")

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)

    def generate(self):
        tc = CMakeToolchain(self)
        tc.variables["BUILD_TESTING"] = False
        tc.variables["BUILD_LIBSSL"] = bool(self.options.build_libssl)
        tc.variables["BUILD_TOOL"] = bool(self.options.build_tool)
        tc.variables["DISABLE_PERL"] = True
        tc.variables["DISABLE_GO"] = True
        tc.variables["ENABLE_SOURCE_MODIFICATION"] = False
        if self.options.no_asm:
            tc.variables["OPENSSL_NO_ASM"] = True
        tc.generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def package(self):
        cmake = CMake(self)
        cmake.install()

        copy(self, "LICENSE", src=self.source_folder,
             dst=os.path.join(self.package_folder, "licenses"))

        rmdir(self, os.path.join(self.package_folder, "lib", "pkgconfig"))
        rmdir(self, os.path.join(self.package_folder, "lib", "cmake"))
        rmdir(self, os.path.join(self.package_folder, "lib", "crypto"))
        rmdir(self, os.path.join(self.package_folder, "lib", "ssl"))

        self._create_cmake_module_variables(
            os.path.join(self.package_folder, self._module_file_rel_path))

    @property
    def _module_file_rel_path(self):
        return os.path.join("lib", "cmake", f"conan-official-{self.name}-variables.cmake")

    def _create_cmake_module_variables(self, module_file):
        # Legacy FindOpenSSL variables (OPENSSL_INCLUDE_DIR, OPENSSL_SSL_LIBRARY, ...).
        # Many projects read these instead of the OpenSSL::* targets; same approach as
        # the openssl recipe so aws-lc stays a drop-in replacement.
        # https://github.com/simplisafe-oss/conan-center-index/blob/97c8296e29447415b1554c33d2005f7b280deed1/recipes/openssl/1.x.x/conanfile.py#L562
        config = str(self.settings.build_type).upper()
        content = textwrap.dedent("""\
            set(OPENSSL_FOUND TRUE)
            if(DEFINED OpenSSL_INCLUDE_DIR)
                set(OPENSSL_INCLUDE_DIR ${OpenSSL_INCLUDE_DIR})
            elseif(DEFINED aws-lc_INCLUDE_DIR_%(config)s)
                set(OPENSSL_INCLUDE_DIR ${aws-lc_INCLUDE_DIR_%(config)s})
            endif()
            if(DEFINED OpenSSL_Crypto_LIBS)
                set(OPENSSL_CRYPTO_LIBRARY ${OpenSSL_Crypto_LIBS})
                set(OPENSSL_CRYPTO_LIBRARIES ${OpenSSL_Crypto_LIBS}
                                             ${OpenSSL_Crypto_DEPENDENCIES}
                                             ${OpenSSL_Crypto_FRAMEWORKS}
                                             ${OpenSSL_Crypto_SYSTEM_LIBS})
            elseif(DEFINED aws-lc_OpenSSL_Crypto_LIBS_%(config)s)
                set(OPENSSL_CRYPTO_LIBRARY ${aws-lc_OpenSSL_Crypto_LIBS_%(config)s})
                set(OPENSSL_CRYPTO_LIBRARIES ${aws-lc_OpenSSL_Crypto_LIBS_%(config)s}
                                             ${aws-lc_OpenSSL_Crypto_DEPENDENCIES_%(config)s}
                                             ${aws-lc_OpenSSL_Crypto_FRAMEWORKS_%(config)s}
                                             ${aws-lc_OpenSSL_Crypto_SYSTEM_LIBS_%(config)s})
            endif()
            if(DEFINED OpenSSL_SSL_LIBS)
                set(OPENSSL_SSL_LIBRARY ${OpenSSL_SSL_LIBS})
                set(OPENSSL_SSL_LIBRARIES ${OpenSSL_SSL_LIBS}
                                          ${OpenSSL_SSL_DEPENDENCIES}
                                          ${OpenSSL_SSL_FRAMEWORKS}
                                          ${OpenSSL_SSL_SYSTEM_LIBS})
            elseif(DEFINED aws-lc_OpenSSL_SSL_LIBS_%(config)s)
                set(OPENSSL_SSL_LIBRARY ${aws-lc_OpenSSL_SSL_LIBS_%(config)s})
                set(OPENSSL_SSL_LIBRARIES ${aws-lc_OpenSSL_SSL_LIBS_%(config)s}
                                          ${aws-lc_OpenSSL_SSL_DEPENDENCIES_%(config)s}
                                          ${aws-lc_OpenSSL_SSL_FRAMEWORKS_%(config)s}
                                          ${aws-lc_OpenSSL_SSL_SYSTEM_LIBS_%(config)s})
            endif()
            if(DEFINED OpenSSL_LIBRARIES)
                set(OPENSSL_LIBRARIES ${OpenSSL_LIBRARIES})
            endif()
            if(DEFINED OpenSSL_VERSION)
                set(OPENSSL_VERSION ${OpenSSL_VERSION})
            endif()
        """ % {"config": config})
        save(self, module_file, content)

    def package_info(self):
        self.cpp_info.set_property("cmake_file_name", "OpenSSL")
        self.cpp_info.set_property("cmake_target_name", "openssl::openssl")
        self.cpp_info.set_property("cmake_target_aliases", ["OpenSSL::OpenSSL"])
        self.cpp_info.set_property("pkg_config_name", "openssl")
        self.cpp_info.set_property("cmake_build_modules", [self._module_file_rel_path])

        crypto = self.cpp_info.components["crypto"]
        crypto.set_property("cmake_target_name", "OpenSSL::Crypto")
        crypto.set_property("pkg_config_name", "libcrypto")
        crypto.libs = ["crypto"]

        if self.settings.os in ["Linux", "FreeBSD"]:
            crypto.system_libs.extend(["pthread", "dl"])

        if self.options.build_libssl:
            ssl = self.cpp_info.components["ssl"]
            ssl.set_property("cmake_target_name", "OpenSSL::SSL")
            ssl.set_property("pkg_config_name", "libssl")
            ssl.libs = ["ssl"]
            ssl.requires = ["crypto"]
            if self.settings.os in ["Linux", "FreeBSD"]:
                ssl.system_libs.append("pthread")
