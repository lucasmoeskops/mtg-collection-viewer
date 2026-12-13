import { Box, List, ListItem, Typography } from "@mui/material";
import Link from "next/link";
import { version } from "../../../../package.json";

export default async function Colofon({ params }: { params: Promise<{ username: string }> }) {
  const { username } = await params;

  return (
    <Box m={2}>
      <Typography variant="h4" gutterBottom>
        Colofon
      </Typography>
      <Typography variant="body1" gutterBottom>
        This application was designed and developed by{" "}
        <Link href="https://github.com/lucasmoeskops" target="blank">
          Lucas Moeskops
        </Link>
        .<br />
        Uses{" "}
        <Link href="https://scryfall.com/docs/api" target="blank">
          Scryfall API
        </Link>{" "}
        as backend service.
      </Typography>
      <Typography variant="body1" gutterBottom>
        Want to use your collection data elsewhere? See the <Link href={`/${username}/api`}>API specification</Link>.
      </Typography>
      <Typography variant="body1" gutterBottom>
        Version {version}
      </Typography>
      <Typography variant="h5" gutterBottom sx={{ marginTop: "20px" }}>
        Change Log
      </Typography>
      <Typography variant="body2" gutterBottom>
        Version 2026.12.13
      </Typography>
      <List>
        <ListItem>
          Newly added cards now get their price history filled in automatically every week, so their price graph and your
          collection value over time include them from the start.
        </ListItem>
      </List>
      <Typography variant="body2" gutterBottom>
        Version 2026.11.4
      </Typography>
      <List>
        <ListItem>
          Your collection value history is now available through an API, including card counts, optionally limited to a
          time period. Ask the administrator for an API key.
        </ListItem>
        <ListItem>
          The API can also show the value history of the cards you own from a single set.
        </ListItem>
        <ListItem>
          The API specification can be found on its own page, linked from the settings and from this colofon.
        </ListItem>
      </List>
      <Typography variant="body2" gutterBottom>
        Version 2026.10.31
      </Typography>
      <List>
        <ListItem>
          Merchant mode: the graph button next to the total card value shows how the value of your whole collection
          developed with every weekly price update. Dashed parts are estimates based on your current collection.
        </ListItem>
      </List>
      <Typography variant="body2" gutterBottom>
        Version 2026.6.23
      </Typography>
      <List>
        <ListItem>
          Added history panel to deck detail page showing modifications to the deck and their timestamps. 
        </ListItem>
        <ListItem>
          Added copy functionality for decks. 
        </ListItem>
        <ListItem>
          Convenience feature: when adding another card to your deck from the Browse tab after a first, it will prefill the last used deck in the dropdown. 
        </ListItem>
      </List>
      <Typography variant="body2" gutterBottom>
        Version 2026.6.14
      </Typography>
      <List>
        <ListItem>
          Fixed failing Scryfall calls because they require a User-Agent header now.
        </ListItem>
      </List>
      <Typography variant="body2" gutterBottom>
        Version 2026.5.26
      </Typography>
      <List>
        <ListItem>
          Deck overview shows total cards in the deck.
        </ListItem>
        <ListItem>
          Deck detail shows total price (estimate) in the deck. Basic lands are not counted.
        </ListItem>
        <ListItem>
          Added a garbage bin panel where cards are moved to when deleting them from the deck.
          This allows accidental deletions to be restoreed.
        </ListItem>
      </List>
      <Typography variant="body2" gutterBottom>
        Version 2026.5.22
      </Typography>
      <List>
        <ListItem>
          Side board doesn&apos;t count towards packages anymore.
        </ListItem>
        <ListItem>
          Fixed an issue where the user had to log in twice to log in successfully.
        </ListItem>
      </List>
      <Typography variant="body2" gutterBottom>
        <strong>2026.5.21</strong>:
      </Typography>
      <List>
        <ListItem>Added a card import mode.</ListItem>
      </List>
      <Typography variant="body2" gutterBottom>
        <strong>2026.5.16</strong>:
      </Typography>
      <List>
        <ListItem>
          Added a deck creation mode that allows to create Commander decks.
        </ListItem>
      </List>
      <Typography variant="body2" gutterBottom>
        <strong>2026.1.2</strong>:
      </Typography>
      <List>
        <ListItem>
          Fix storage for special cards with numbers like 269a / 269b.
        </ListItem>
      </List>
      <Typography variant="body2" gutterBottom>
        <strong>2025.11.22</strong>:
      </Typography>
      <List>
        <ListItem>
          Added support for account settings and some settings.
        </ListItem>
        <ListItem>
          Added a linting configuration and optimized some parts of the code.
        </ListItem>
      </List>
      <Typography variant="body2" gutterBottom>
        <strong>2025.11.12</strong>:
      </Typography>
      <List>
        <ListItem>
          Added support to search by query to the collection editor.
        </ListItem>
        <ListItem>
          Fix calculation error for total cards in merchant mode. (Thanks to
          Renske)
        </ListItem>
        <ListItem>
          Fix issue where cards of the previous user would remain visible after
          logging out and logging in as a different user.
        </ListItem>
      </List>
      <Typography variant="body2" gutterBottom>
        <strong>2025.11.7</strong>:
      </Typography>
      <List>
        <ListItem>Better support for mobile.</ListItem>
        <ListItem>
          Make background more stable in case of slow API&apos;s, and provide a
          default initial image.
        </ListItem>
      </List>
      <Typography variant="body2" gutterBottom>
        <strong>2025.11.5</strong>:
      </Typography>
      <List>
        <ListItem>
          Background stays the same once you login. Changes every 15 seconds on
          the intro screen.
        </ListItem>
        <ListItem>Add search option in editor set list.</ListItem>
        <ListItem>Remove artificial delay in AccountContextProvider.</ListItem>
      </List>
      <Typography variant="body2" gutterBottom>
        <strong>2025.11.2</strong>:
      </Typography>
      <List>
        <ListItem>Integrated the Collection Editor into this project.</ListItem>
        <ListItem>
          Added a login option with password to enable editing functions.
        </ListItem>
        <ListItem>
          Reworked menu to allow different views than card views.
        </ListItem>
        <ListItem>Added a home, settings and colofon page.</ListItem>
      </List>
      <Typography variant="body2" gutterBottom>
        <strong>2025.11.1</strong>:
      </Typography>
      <List>
        <ListItem>Every screen now has a background image.</ListItem>
        <ListItem>
          Current applied filters are written as readable string in the
          overview.
        </ListItem>
        <ListItem>
          Filter context is cleared when switching between different view modes.
        </ListItem>
        <ListItem>
          Fixed an issue that filter context was not saved when refreshing the
          page.
        </ListItem>
        <ListItem>Improved the error screen flashing issues.</ListItem>
      </List>
      <Typography variant="body2" gutterBottom>
        <strong>2025.10.28</strong>:
      </Typography>
      <List>
        <ListItem>
          Improved the login screen with a nice random card artwork background
          image.
        </ListItem>
        <ListItem>
          Fixed a bug that a graph icon is not shown on a card if the current
          price change is exactly 0.
        </ListItem>
      </List>
      <Typography variant="body2" gutterBottom>
        <strong>2025.10.25</strong>:
      </Typography>
      <List>
        <ListItem>
          Added an icon next to cards in the merchant mode that shows a pop-up
          with their price history since july 2025.
        </ListItem>
      </List>
      <Typography variant="body2" gutterBottom>
        <strong>2025.10.09</strong>:
      </Typography>
      <List>
        <ListItem>
          Newly added cards will show up directly instead of after a new
          release.
        </ListItem>
      </List>
      <Typography variant="body2" gutterBottom>
        <strong>2025.08.30</strong>:
      </Typography>
      <List>
        <ListItem>Added a loader component.</ListItem>
      </List>
      <Typography variant="body2" gutterBottom>
        <strong>2025.08.08</strong>:
      </Typography>
      <List>
        <ListItem>Implemented support for multiple accounts.</ListItem>
      </List>
    </Box>
  );
}
