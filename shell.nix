let
  pkgs = import <nixpkgs> { config.allowUnfree = true; };
in
pkgs.mkShell {
  packages = with pkgs; [
    (python313.withPackages (
      p: with p; [
        ipython
        uvicorn
        fastapi
        pydantic
        jinja2
        python-multipart
        markdown
      ]
    ))
  ];
}
