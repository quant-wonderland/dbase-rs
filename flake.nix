{
  description = "Rust DBF reader and writer with Python bindings";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-26.11";

  outputs =
    { self, nixpkgs }:
    let
      system = "x86_64-linux";
      pkgs = import nixpkgs {
        inherit system;
        overlays = [ self.overlays.default ];
      };
    in
    {
      overlays.default = final: prev: {
        pythonPackagesExtensions = prev.pythonPackagesExtensions ++ [
          (python-final: python-prev: {
            dbase = python-final.callPackage ./nix/pkgs/self { };
          })
        ];
      };

      packages.${system}.default = pkgs.python3Packages.dbase;

      devShells.${system} = {
        default = pkgs.mkShell {
          name = "maturin-basics";
          packages = [
            pkgs.maturin
            (pkgs.python3.withPackages (
              ps: with ps; [
                numpy
                dbfread
                dbf
                dbase
              ]
            ))
            pkgs.rustc
            pkgs.cargo
            pkgs.clippy
            pkgs.rustfmt
            pkgs.rust-analyzer
          ];
          RUST_SRC_PATH = pkgs.rustPlatform.rustLibSrc;
          RUST_BACKTRACE = "full";
        };

        test = pkgs.mkShell {
          name = "maturin-basics-test";
          packages = [ pkgs.python3 ];
        };
      };
    };
}
