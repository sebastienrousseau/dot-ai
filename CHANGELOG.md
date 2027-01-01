# Changelog

The dot family releases together, and every member has the same version.
A version without a change in this program says so.

## [0.2.584]

- The `dot` of Graphviz is not taken for that of the dotfiles any more. Where
  ours is missing, each thing that needs it says so; the thread showed the help
  of Graphviz as the agent's answer. A program of that name that does not
  say its version within five seconds is not ours.
- In tmux 3.6, as on Ubuntu 26.04, `dot ai` and tmux no longer ask each other for
  the background without end when the terminal turns from light to dark. It took
  a lot of work of the computer, and the colours did not follow.
- A click on "+ New" goes to the box to write in, also from the search field.
- Why an agent was stopped, such as a limit that is reached, stays in sight
  when a last tool call comes after it. It was folded away with the work.
- `dot ai status`, the bar of tmux and the notification know of an agent of
  `dot ai` that waits for the person. They knew only of agents with hooks.
- A first message that is a command which starts an AI tool, such as
  `cd x && claude --resume`, is not sent at once: it says to run it in a shell,
  and Enter again sends it.
- The colours follow a terminal that turns from light to dark while the program
  runs, also one that does not say so: coming back to the window, a key or a
  click asks it again. The tmux around the program answered with the old colour.
- Text on a raised ground has an ink of its own, so that it can be read at 7:1
  even before the colours have changed.
- The bar of the dotfiles is there at the bottom: session, folder and time.
  Without their tmux settings there is no bar, as before. The line `1:env` on
  top is gone.

## [0.2.584]

- What it does has not changed.

## [0.2.583]

- First release from a repository of its own. Until 0.2.582 the program was a
  part of [dotfiles](https://github.com/sebastienrousseau/dotfiles), and its history came along.
- The program is `dot-ai`, no longer `dot-ai-tui`. What it does has not changed.
