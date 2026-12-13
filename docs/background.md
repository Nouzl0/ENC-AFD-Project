(background)=
# Background

Most studies on AI and stocks look at firms that use AI or invest in it, and studies on links between markets usually compare whole countries. This paper looks at something in between: a supply chain, where European firms depend on what US firms spend on AI. The paper compares four groups of stocks: US AI chip firms, European AI suppliers, and two European groups without AI exposure. The firms and the crash days are chosen by fixed rules, not by hand, so the cases that fit the story cannot be picked.

Measuring whether a US shock reaches European suppliers sounds simple, but in practice it has four traps. The first is that AI suppliers fall more than food producers in any sell-off, so a raw fall says little. The event study, as described by @MacKinlay1997, handles this. It estimates how a stock normally moves with the whole market and counts only the *abnormal return*, the part of the move that the market does not explain. Because many firms react on the same day and their returns are not independent, each group is tested as one portfolio.

The second trap is timing. European markets close at 17:30, while US markets trade until 22:00 Central European time, so news from the US afternoon reaches European prices only the next morning. @Dimson1979 shows that ignoring this delay makes the link between markets look too weak, so the next-day reaction is always included. This also makes it possible to ask when Europe reacts.

The third trap is that correlations rise on their own when markets are volatile. @ForbesRigobon2002 show that a crisis can make two markets look more connected even if nothing has changed. The analysis therefore measures how much one market moves per 1 % move of the other, and not only the correlation.

The last trap concerns change over time. To see if something changed after ChatGPT, AI suppliers are compared with other European firms before and after, a method called difference-in-differences. @BertrandDufloMullainathan2004 warn that it easily finds effects that are not there, so with only 15 firms per group every result is checked with stricter methods as well. Together, these tools give the event study for crash days, the before-and-after comparison for ChatGPT, and simple regressions for how much of a US move reaches Europe, and when.
