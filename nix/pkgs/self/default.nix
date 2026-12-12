{
  stdenv,
  lib,
  buildPythonPackage,
  fetchFromGitHub,
  pytestCheckHook,
  pythonOlder,
  rustPlatform,
  numpy
}:

buildPythonPackage rec {
  pname = "dbase";
  version = "0.1.0";
  format = "pyproject";

  disabled = pythonOlder "3.7";

  src = ../../..;

  cargoDeps = rustPlatform.importCargoLock { lockFile = ../../../Cargo.lock; };

  nativeBuildInputs = with rustPlatform; [
    cargoSetupHook
    maturinBuildHook
  ];

  propagatedBuildInputs = [
    numpy
  ];

  pythonImportsCheck = [ "dbase" ];
}
