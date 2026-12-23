# PM-045: Nobody could sign in for 26 minutes

## Summary
Sign-in failed for all staff and customers for 26 minutes. People who were already signed in were fine until their token ran out. The cause was a single host whose clock was 40 seconds fast.

## Detail
A host was rebuilt and came up without its time service. An identity pod was placed on it. Tokens from this pod had a start time in the future, and every other service refused them with IDN-8006. One pod out of nine was bad. The login page asks for three tokens in a row, so about a third of the attempts failed at first. Clients then retried without a pause, which filled the password queue and turned a partial failure into a full one.

## How we found it
The first theory was an expired signing key, and 15 minutes went into checking it. The answer came from a support agent, who noticed that error times in the screenshots were later than the time on her own screen.

## Actions
A pod now refuses to start when its host differs from three time servers by more than two seconds. Clients wait longer after each failed sign-in. The status page has a prepared text for sign-in problems, because writing one took ten minutes.
