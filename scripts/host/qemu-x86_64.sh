#!/usr/bin/env bash
# Boot a kernel and initramfs in an x86-64 QEMU virtual machine.
#
# Safe by design: the VM gets no disk, no host directory share, and only
# user-mode (NAT) networking with no port forwarding. It cannot touch host
# storage. Quit the guest console with: Ctrl-A then X.
set -euo pipefail

usage() {
    cat <<USAGE
Usage: ${0##*/} --kernel PATH --initrd PATH [--append "EXTRA ARGS"] [--memory SIZE] [--dry-run]

  --kernel PATH   x86-64 bzImage readable by you (required)
  --initrd PATH   initramfs archive, e.g. from platforms/qemu/make-initramfs.sh (required)
  --append ARGS   extra kernel command-line arguments (default: none)
  --memory SIZE   guest RAM, QEMU syntax (default: 512M)
  --dry-run       print the QEMU command without running it
USAGE
}

kernel="" initrd="" extra="" memory="512M" dry_run=0
while [ $# -gt 0 ]; do
    case "$1" in
        --kernel) kernel="${2:?--kernel needs a value}"; shift 2 ;;
        --initrd) initrd="${2:?--initrd needs a value}"; shift 2 ;;
        --append) extra="${2:?--append needs a value}"; shift 2 ;;
        --memory) memory="${2:?--memory needs a value}"; shift 2 ;;
        --dry-run) dry_run=1; shift ;;
        -h|--help) usage; exit 0 ;;
        *) echo "Unknown argument: $1" >&2; usage >&2; exit 2 ;;
    esac
done

if [ -z "$kernel" ] || [ -z "$initrd" ]; then
    usage >&2
    exit 2
fi
for file in "$kernel" "$initrd"; do
    if [ ! -r "$file" ] || [ ! -f "$file" ]; then
        echo "Not a readable file: $file" >&2
        exit 1
    fi
done

# KVM is faster but optional; TCG emulation works everywhere (slowly).
accel="tcg"
if [ -r /dev/kvm ] && [ -w /dev/kvm ]; then
    accel="kvm"
fi

cmdline="console=ttyS0 panic=-1 ${extra}"
command=(
    qemu-system-x86_64
    -machine "q35,accel=${accel}"
    -cpu max
    -m "$memory"
    -smp 2
    -kernel "$kernel"
    -initrd "$initrd"
    -append "$cmdline"
    -nographic
    -no-reboot
    -nic "user,model=virtio-net-pci"
)

echo "Accelerator: ${accel}" >&2
printf '%q ' "${command[@]}"
printf '\n'
if [ "$dry_run" -eq 1 ]; then
    exit 0
fi
if ! command -v qemu-system-x86_64 >/dev/null 2>&1; then
    echo "qemu-system-x86_64 not found; install your distribution's QEMU system package." >&2
    exit 1
fi
exec "${command[@]}"
