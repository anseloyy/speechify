{pkgs}: {
  deps = [
    pkgs.libev
    pkgs.ffmpeg-full
    pkgs.espeak-ng
    pkgs.postgresql
    pkgs.openssl
  ];
}
