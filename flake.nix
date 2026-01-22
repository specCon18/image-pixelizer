# flake.nix
{
  description = "Pure-Nix dev shell for Python 3.13 + Pillow 11.3.0 (PNG in/out)";

  # Use unstable to get python3.13 easily
  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs = { self, nixpkgs }:
  let
    systems = [ "x86_64-linux" "aarch64-linux" "x86_64-darwin" "aarch64-darwin" ];

    forEachSystem = f:
      nixpkgs.lib.genAttrs systems (system:
        let
          overlays = [
            # Overlay to pin python313Packages.pillow to 11.3.0 from PyPI
            (final: prev:
              let
                py = prev.python313Packages;
              in {
                python313Packages = prev.python313Packages // {
                  pillow = py.buildPythonPackage rec {
                    pname = "pillow";
                    version = "11.3.0";
                    format = "pyproject";

                    src = prev.fetchPypi {
                      inherit pname version;
                      # First build will fail with the correct hash to paste here:
                      hash = prev.lib.fakeSha256;
                    };

                    nativeBuildInputs = with prev; [
                      pkg-config
                    ];

                    # Link against the usual libraries Pillow uses
                    buildInputs = with prev; [
                      zlib
                      libpng
                      libjpeg
                      libtiff
                      libwebp
                      openjpeg
                      freetype
                      lcms2
                      harfbuzz
                      tcl
                      tk
                    ];

                    propagatedBuildInputs = [ ];

                    # Pillow uses pyproject (PEP 517)
                    pyproject = true;

                    # Optional: enable tests if desired (slower)
                    doCheck = false;

                    meta = (prev.python313Packages.pillow.meta or {}) // {
                      description = "Python Imaging Library (Fork) pinned to 11.3.0";
                    };
                  };
                };
              })
          ];

          pkgs = import nixpkgs { inherit system overlays; };

          python = pkgs.python313.withPackages (ps: [
            ps.pillow
          ]);
        in f pkgs python
      );
  in {
    devShells = forEachSystem (pkgs: python: {
      default = pkgs.mkShell {
        packages = [
          python
          pkgs.ruff      # optional: linter
          pkgs.pyright   # optional: type checker
        ];
        shellHook = ''
          echo "✅ Dev shell ready with Python 3.13 + Pillow 11.3.0"
          echo "Try: python -c 'import PIL; print(PIL.__version__)'"
        '';
      };
    });
  };
}

