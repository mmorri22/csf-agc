# University of Notre Dame Computing in Spaceflight: Apollo Guidance Computer Environment

<p align="center">
  <img src="images/nd_csf.png?raw=true" alt="Notre Dame Computing in Spaceflight" height="200" />
  <img src="images/ApolloPatchA.png?raw=true" alt="Notre Dame Computing in Spaceflight" height="200" />
</p>

## Author

[Matthew Morrison](https://engineering.nd.edu/faculty/matthew-morrison/), Associate Teaching Professor, [Computer Science and Engineering](https://cse.nd.edu),  University of Notre Dame - [LinkedIn](https://www.linkedin.com/in/gregariousmatt/)

## Credits

The simulator, DSKY and flight software transcriptions are the work of Ronald Burkey and the
[Virtual AGC Project](https://github.com/virtualagc/virtualagc), whose software is under the GNU General Public License.
This image is built from commit `3d82d6b`, with the changes in [docker/csf-hooks.py](docker/csf-hooks.py) and a different install folder.
Tic-Tac-Toe is by Lena Ku and Neil Fraser and is in the public domain.

## Overview

This repository puts the Apollo Guidance Computer (AGC) in a Docker container on your own computer:

- The [Virtual AGC](https://www.ibiblio.org/apollo/) assembler (`yaYUL`) and simulator (`yaAGC`)
- The DSKY, the astronauts' display and keyboard, in your web browser
- The Apollo flight software, including Luminary 99 and Comanche 55
- `agc test`, for testing your programs with directed and constrained random tests

You edit your code in VS Code, which connects to the container.

| Your computer | Follow |
|:---|:---|
| Windows 10 or 11 | Steps 1W, 2, 3, 4 |
| Mac | Steps 1M, 2, 3, 4 |
| Linux | Steps 1L, 2, 3, 4 |

If you already set up [csf-sgl](https://github.com/mmorri22/csf-sgl), Step 1 is done. Start at Step 2.

---

## Step 1W: Install WSL and Docker Desktop (Windows)

On Windows, every command in this guide runs inside **WSL**, a Linux system built into
Windows. You need Windows 10 version 22H2, or Windows 11 version 23H2 or newer, 64-bit.

### 1W.1 Install WSL with Ubuntu. 

Open **PowerShell** as administrator (right-click it, then **Run as administrator**) and run:

    wsl --install

Restart Windows when it asks. Ubuntu then opens and asks you to make a Linux user name
and password. These are separate from your Windows login. Remember the password: `sudo`
asks for it.

If WSL was already installed, update it instead:

    wsl --update

### 1W.2 Install Docker Desktop. 

Download **Docker Desktop for Windows** from https://www.docker.com/products/docker-desktop/ and run the installer. On the
Configuration page, select **Use WSL 2 instead of Hyper-V**. Docker Desktop is free for
education and personal use.

### 1W.3 Connect Docker to Ubuntu.

Open Docker Desktop. Go to **Settings**, then **Resources**, then **WSL integration**, turn on **Ubuntu**, and click **Apply**.

### 1W.4 Open WSL.

Open **Command Prompt** and type:

    wsl

From here on, type every command at this Linux prompt, not in Command Prompt. Go to your
Linux home folder first:

    cd ~

Continue with Step 2.

## Step 1M: Install Docker Desktop (Mac)

### 1M.1 Install Docker Desktop.

Download **Docker Desktop for Mac** from
https://www.docker.com/products/docker-desktop/. Choose the download for your chip:
**Apple silicon** for M1 or later, **Intel** for older Macs. To check, open the Apple
menu, then **About This Mac**, and look at **Chip** or **Processor**.

Open the downloaded file, drag Docker into **Applications**, then open Docker from
Applications and accept the agreement. Docker Desktop is free for education and personal
use.

### 1M.2 Open Terminal.

Open **Terminal** (in Applications, then Utilities). Type every
command in this guide there. If `git` is not installed, the first `git` command offers to
install it. Accept, then run the command again.

Continue with Step 2.

## Step 1L: Install Docker (Linux)

Install Docker Engine for your distribution from https://docs.docker.com/engine/install/,
then let your account use it without `sudo`:

    sudo usermod -aG docker $USER

Log out and back in. Continue with Step 2.

---

## Step 2: Install the AGC environment

Docker Desktop must be open and running for these steps. Its whale icon appears beside
the clock (Windows) or in the menu bar (Mac).

### 2.1 Download this repository:

    git clone https://github.com/mmorri22/csf-agc.git
    cd csf-agc

### 2.2 Download the Apollo Guidance Computer.

    ./csf-build-docker

This downloads about 650 MB. It ends with `Done. Next: ./csf-run-docker --check`

### 2.3 Check that everything works.

    ./csf-run-docker --check

The last line must be:

    13 passed, 0 failed

If it is not, send the full output to your instructor.

## Step 3: Set up VS Code

### 3.1 Install VS Code

Go to https://code.visualstudio.com/ and follow the directions for your Operating System.

### 3.2 Install the Dev Containers extension.

In VS Code, click the **Extensions** icon on the left (four squares), search for **Dev Containers** (by Microsoft), and click
**Install**.

### 3.3 Start the container.

In WSL (Windows), Terminal (Mac) or a terminal (Linux), from the `csf-agc` folder:

    ./csf-run-docker

You will see this prompt, which means you are inside the container:

    csf-agc:~/work$

Leave this window open.

### 3.4 Connect VS Code to the container.

In VS Code, press **F1** and run **Dev Containers: Attach to Running Container...**, then choose **/csf-agc-container**.
A new VS Code window opens. The first time, VS Code takes a minute to set itself up inside the container.

### 3.5 Open your folder.

In the new window, choose **File**, then **Open Folder**, type `/home/csf/work`, and click **OK**.

### 3.6 Open a terminal.

Choose **Terminal**, then **New Terminal**. This terminal is inside the container.

## Step 4: Run your first AGC program

In the VS Code terminal:

    cd ~/work/examples/01-hello
    agc run hello.agc

Open <http://localhost:6080> in your web browser. The DSKY shows 22692. Now test it:

    agc test test_hello.py

The test says NO-GO. The display and the test are both right. Find out why.

Your environment is ready.

---

## Every time you work

1. Open Docker Desktop and wait for it to start.
2. In WSL (Windows), Terminal (Mac) or a terminal (Linux), in the `csf-agc` folder, run `./csf-run-docker`.
3. In VS Code, attach to `/csf-agc-container` (Step 3.4).
4. Open the DSKY at <http://localhost:6080>.

When you are done, type `exit` in the `csf-run-docker` window, then run `./csf-run-docker --stop`.

**Which window am I in?** Look at the prompt.

- `csf-agc:` is the container, including the VS Code terminal once it is attached. Run every `agc` command here.
- Anything else is your own computer. Run `./csf-build-docker` and `./csf-run-docker` here.

## The commands

| Command | What it does |
|:---|:---|
| `agc build hello.agc` | Assembles your program |
| `agc run hello.agc` | Assembles it and runs it on the DSKY |
| `agc test test_hello.py` | Runs a test script, with no DSKY window |
| `agc sim` | Opens the full simulator: Luminary, Comanche and the other missions |
| `agc stop` | Stops everything |

The [Apollo AGC Blue Sheet](docker/course/Apollo_AGC_Blue_Sheet_v2.pdf) lists the instructions, registers and DSKY codes.

## All the tests

Two programs come in two versions: one that looks right but is not ready to fly, and a corrected one whose name ends in `_flight`. Run both and compare.

| In folder | Command | Result |
|:---|:---|:---|
| `~/work/examples/01-hello` | `agc test test_hello.py` | NO-GO |
| `~/work/examples/01-hello` | `agc test test_hello.py hello_flight.agc` | GO |
| `~/work/examples/02-average` | `agc test test_average.py` | NO-GO |
| `~/work/examples/02-average` | `agc test test_average.py average_flight.agc` | GO |
| `~/work/examples/03-tictactoe` | `agc test test_tictactoe.py` | GO |

`average.agc` is one subroutine, not a whole program, so test it instead of running it. Its test script, `test_average.py`, is a complete constrained random test: a model, directed tests, a constraint, a seed and coverage. Use it as the pattern for your own.

In Tic-Tac-Toe, `1` to `9` place your move, RSET starts a new game, `-` is for two players, and `+` brings back the computer player.

## Changing Luminary

    cp -r /opt/agc/Resources/source/Luminary099 ~/work/
    cd ~/work/Luminary099
    agc run MAIN.agc lm

## Where your files are

Everything in `~/work` is in the `home` folder inside `csf-agc` on your own computer. It is not
deleted when the container is. If you delete `examples`, the next `./csf-run-docker` puts back a fresh copy.

| Computer | Open the folder in |
|:---|:---|
| Windows | File Explorer: run `explorer.exe home` in WSL from the `csf-agc` folder |
| Mac | Finder: run `open home` in Terminal from the `csf-agc` folder |
| Linux | `csf-agc/home` |

## When the instructor updates the environment

In the `csf-agc` folder:

    git pull
    ./csf-build-docker
    ./csf-run-docker --check

`csf-run-docker` replaces the old container by itself. Your files are kept, including your copy of `examples`.

## When something goes wrong

| What you see | What to do |
|:---|:---|
| `Docker is not running` | Open Docker Desktop and wait until it says it is running, then try again. |
| `Run ./csf-build-docker first` | The image is not on this computer yet. Do Step 2.2. |
| `agc: command not found` | You are on your own computer. Run `./csf-run-docker`, or use the attached VS Code terminal. |
| VS Code does not list `/csf-agc-container` | Run `./csf-run-docker` first. |
| `port is already allocated` | Another program is using port 6080. Close it, or change `csf_port` in `csf-config.sh`. |
| The DSKY page does not load | Run `./csf-run-docker` again, then reload the page. |
| Anything strange inside the container | Run `./csf-run-docker --stop`, then `./csf-run-docker`. Your files are kept. |

---

## Instructor: Building the Image

Students never use the `image-build` folder. It holds only the build recipes, no passwords or keys.
The complete steps are in [image-build/BUILDING.md](image-build/BUILDING.md). In short:

    cd image-build
    ./csf-build-image docker amd64
    ./csf-build-image docker arm64
    ../csf-run-docker --check           # must say 13 passed, 0 failed
    ./csf-build-image push              # after docker login ghcr.io
