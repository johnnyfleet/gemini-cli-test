{
  description = "A development shell for the Trello CFD project";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
  };

  outputs = { self, nixpkgs }:
    let
      system = "x86_64-linux";
      pkgs = import nixpkgs {
        inherit system;
      };
    in
    {
      devShells.${system}.default = pkgs.mkShell {
        buildInputs = with pkgs; [
          python311
          (python311.pkgs.pip)
          (python311.pkgs.venvShellHook)
          pkgs.nodejs_20
          pkgs.nodePackages.npm
          pkgs.tailwindcss
          direnv
          nix-direnv
          pkgs.dotenv
        ];
        
        shellHook = ''
          echo "Entering development shell..."
          export VENV_DIR="./.venv"
          export PATH="$VENV_DIR/bin:$PATH"
          if [ -f .env ]; then
            source .env
          fi
          if [ -n "$TRELLO_API_KEY" ]; then
            export TRELLO_API_KEY=$TRELLO_API_KEY
          fi
          if [ -n "$TRELLO_API_TOKEN" ]; then
            export TRELLO_API_TOKEN=$TRELLO_API_TOKEN
          fi
        '';
      };
    };
}
