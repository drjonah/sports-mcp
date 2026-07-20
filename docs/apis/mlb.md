# MLB API Endpoints

- **Base URL:** `https://statsapi.mlb.com/api/v1`
- **Requires API Key:** false
- **Format:** JSON

Common IDs: `sportId=1` (MLB), AL `103`, NL `104`. Game type `R` = regular season. Most responses include a `copyright` field (omitted below).

## Endpoints

### attendance

Returns club attendance records and aggregate totals for a team, league, or date.

`GET https://statsapi.mlb.com/api/v1/attendance?teamId={teamId}&leagueId={leagueId}&leagueListId={leagueListId}&season={season}&date={date}&gameType={gameType}`

**Params**
- `teamId` / `leagueId` / `leagueListId` — one required (filter scope)
- `season` — year
- `date` — `YYYY-MM-DD`
- `gameType` — e.g. `R`

**Returns**
- `records` — attendance by club/date
- `aggregateTotals` — summed attendance

### awards

Lists awards available for a sport or league.

`GET https://statsapi.mlb.com/api/v1/awards?sportId={sportId}&leagueId={leagueId}`

**Params**
- `sportId` — sport filter
- `leagueId` — league filter

**Returns**
- `awards` — award directory (`awardId`, name, description)

### awards_recipients

Returns recipients of a given award, optionally filtered by season.

`GET https://statsapi.mlb.com/api/v1/awards/{awardId}/recipients?season={season}&sportId={sportId}&leagueId={leagueId}`

**Params**
- `awardId` — path; from `/awards` (e.g. `MLBMVP`)
- `season` — year filter
- `sportId`, `leagueId` — optional filters
- `hydrate` — embed related objects

**Returns**
- Award recipient list for the given award (when available)

### conferences

Lists conferences (mainly MiLB / PCL).

`GET https://statsapi.mlb.com/api/v1/conferences?conferenceId={conferenceId}&season={season}`

**Params**
- `conferenceId` — optional single conference
- `season` — year

**Returns**
- `conferences` — conference directory (mainly MiLB / PCL)

### divisions

Lists divisions with league, sport, and abbreviation metadata.

`GET https://statsapi.mlb.com/api/v1/divisions?divisionId={divisionId}&leagueId={leagueId}&sportId={sportId}&season={season}`

**Params**
- `divisionId`, `leagueId`, `sportId`, `season` — optional filters

**Returns**
- `divisions` — name, id, league, sport, abbreviation

### draft

Returns draft picks, the live draft feed, or the prospect pool for a year.

`GET https://statsapi.mlb.com/api/v1/draft/{year}`

`GET https://statsapi.mlb.com/api/v1/draft/{year}/latest`

`GET https://statsapi.mlb.com/api/v1/draft/prospects/{year}`

**Params**
- `year` — draft year (path)
- `latest` — live draft feed (path segment; query filters ignored)
- `prospects` — prospect pool (path segment; not with `latest`)
- `limit`, `round`, `name`, `school`, `state`, `country`, `position`, `teamId`, `playerId` — filters

**Returns**
- `drafts` — rounds and picks (team, person, school, position, bonus)

### game

Full live game feed with plays, boxscore, and linescore.

`GET https://statsapi.mlb.com/api/v1/game/{gamePk}/feed/live?timecode={timecode}&hydrate={hydrate}`

**Params**
- `gamePk` — game primary key (required)
- `timecode` — snapshot time
- `hydrate` — embed extras

**Returns**
- Full live feed: game data, plays, boxscore, linescore (may 404 for some historical games)

### game_diff

Returns a patch of live-feed changes between two timecodes.

`GET https://statsapi.mlb.com/api/v1/game/{gamePk}/feed/live/diffPatch?startTimecode={startTimecode}&endTimecode={endTimecode}`

**Params**
- `gamePk` — required
- `startTimecode`, `endTimecode` — both required; diff window

**Returns**
- Patch of live-feed changes between timecodes

### game_timestamps

Lists available live-feed timecodes for a game.

`GET https://statsapi.mlb.com/api/v1/game/{gamePk}/feed/live/timestamps`

**Params**
- `gamePk` — required

**Returns**
- List of available live-feed timecodes

### game_changes

Lists games updated since a given timestamp.

`GET https://statsapi.mlb.com/api/v1/game/changes?updatedSince={updatedSince}&sportId={sportId}&gameType={gameType}&season={season}`

**Params**
- `updatedSince` — required; ISO timestamp
- `sportId`, `gameType`, `season` — filters

**Returns**
- `dates`, `totalGames`, `totalItems` — games updated since the timestamp

### game_contextMetrics

Returns win and sac-fly probabilities for a game snapshot.

`GET https://statsapi.mlb.com/api/v1/game/{gamePk}/contextMetrics?timecode={timecode}`

**Params**
- `gamePk` — required
- `timecode` — snapshot time

**Returns**
- `homeWinProbability`, `awayWinProbability`
- Sac-fly probabilities by field
- `game` — game summary

### game_winProbability

Returns per-play win probability points for a game.

`GET https://statsapi.mlb.com/api/v1/game/{gamePk}/winProbability?timecode={timecode}`

**Params**
- `gamePk` — required
- `timecode` — snapshot time

**Returns**
- Array of per-play win probability points

### game_boxscore

Returns batting, pitching, and fielding lines plus officials and top performers.

`GET https://statsapi.mlb.com/api/v1/game/{gamePk}/boxscore?timecode={timecode}`

**Params**
- `gamePk` — required
- `timecode` — snapshot time

**Returns**
- `teams` — batting/pitching/fielding lines
- `officials`, `info`, `pitchingNotes`, `topPerformers`

### game_content

Returns highlights, editorial, media, and game notes for a game.

`GET https://statsapi.mlb.com/api/v1/game/{gamePk}/content?highlightLimit={highlightLimit}`

**Params**
- `gamePk` — required
- `highlightLimit` — max highlights

**Returns**
- `highlights`, `editorial`, `media`, `summary`, `gameNotes`

### game_color

Returns the color/broadcast feed for a game.

`GET https://statsapi.mlb.com/api/v1/game/{gamePk}/feed/color?timecode={timecode}`

**Params**
- `gamePk` — required
- `timecode` — snapshot time

**Returns**
- Color/broadcast feed for the game

### game_color_diff

Returns a patch of color-feed changes between two timecodes.

`GET https://statsapi.mlb.com/api/v1/game/{gamePk}/feed/color/diffPatch?startTimecode={startTimecode}&endTimecode={endTimecode}`

**Params**
- `gamePk` — required
- `startTimecode`, `endTimecode` — both required

**Returns**
- Color-feed diff patch

### game_color_timestamps

Lists available color-feed timecodes for a game.

`GET https://statsapi.mlb.com/api/v1/game/{gamePk}/feed/color/timestamps`

**Params**
- `gamePk` — required

**Returns**
- Color-feed timecode list

### game_linescore

Returns inning-by-inning score and current count/state.

`GET https://statsapi.mlb.com/api/v1/game/{gamePk}/linescore?timecode={timecode}`

**Params**
- `gamePk` — required
- `timecode` — snapshot time

**Returns**
- `innings`, `teams`, `currentInning`, `inningState`
- `balls`, `strikes`, `outs`, `offense`, `defense`

### game_playByPlay

Returns all plays, scoring plays, and plays grouped by inning.

`GET https://statsapi.mlb.com/api/v1/game/{gamePk}/playByPlay?timecode={timecode}`

**Params**
- `gamePk` — required
- `timecode` — snapshot time

**Returns**
- `allPlays`, `currentPlay`, `playsByInning`, `scoringPlays`

### game_uniforms

Returns home and away uniform info for one or more games.

`GET https://statsapi.mlb.com/api/v1/uniforms/game?gamePks={gamePks}`

**Params**
- `gamePks` — required; comma-separated game IDs

**Returns**
- `uniforms` — home/away uniform info per game

### gamePace

Returns pace-of-play metrics by team, league, or sport.

`GET https://statsapi.mlb.com/api/v1/gamePace?season={season}&teamIds={teamIds}&leagueIds={leagueIds}&sportId={sportId}&gameType={gameType}&startDate={startDate}&endDate={endDate}&venueIds={venueIds}`

**Params**
- `season` — required
- `teamIds`, `leagueIds`, `sportId`, `gameType` — filters
- `startDate`, `endDate`, `venueIds` — optional range/venue filters

**Returns**
- `teams`, `leagues`, `sports` — pace-of-play metrics

### highLow

Returns high/low leaders for a sorted stat at player, team, or other org levels.

`GET https://statsapi.mlb.com/api/v1/highLow/{orgType}?sortStat={sortStat}&season={season}&statGroup={statGroup}&gameType={gameType}&teamId={teamId}&leagueId={leagueId}&sportIds={sportIds}&limit={limit}`

**Params**
- `orgType` — path; `player`, `team`, `division`, `league`, `sport`, or `types`
- `sortStat` + `season` — required together
- `statGroup`, `gameType`, `teamId`, `leagueId`, `sportIds`, `limit` — filters

**Returns**
- `highLowResults` — highs/lows for the sorted stat

### homeRunDerby

Returns Home Run Derby results, bracket, or pool for an event.

`GET https://statsapi.mlb.com/api/v1/homeRunDerby/{gamePk}`

`GET https://statsapi.mlb.com/api/v1/homeRunDerby/{gamePk}/bracket`

`GET https://statsapi.mlb.com/api/v1/homeRunDerby/{gamePk}/pool`

**Params**
- `gamePk` — required (HR Derby event)
- `bracket` / `pool` — optional path segments

**Returns**
- Derby bracket/pool results for that event

### league

Lists leagues for a sport or set of league IDs.

`GET https://statsapi.mlb.com/api/v1/league?sportId={sportId}&leagueIds={leagueIds}&seasons={seasons}`

**Params**
- `sportId` and/or `leagueIds` — required (scope)
- `seasons` — year filter

**Returns**
- `leagues` — league directory

### leagues

Alternate path that lists leagues for a sport.

`GET https://statsapi.mlb.com/api/v1/leagues?sportId={sportId}`

**Params**
- `sportId` — sport filter

**Returns**
- `leagues` — same shape as `league` (alternate path)

### league_allStarBallot

Returns All-Star ballot nominees for a league and season.

`GET https://statsapi.mlb.com/api/v1/league/{leagueId}/allStarBallot?season={season}`

**Params**
- `leagueId` — path; required
- `season` — required

**Returns**
- `people` — All-Star ballot nominees

### league_allStarWriteIns

Returns All-Star write-in candidates for a league and season.

`GET https://statsapi.mlb.com/api/v1/league/{leagueId}/allStarWriteIns?season={season}`

**Params**
- `leagueId` — path; required
- `season` — required

**Returns**
- `people` — All-Star write-in candidates

### league_allStarFinalVote

Returns All-Star final-vote candidates for a league and season.

`GET https://statsapi.mlb.com/api/v1/league/{leagueId}/allStarFinalVote?season={season}`

**Params**
- `leagueId` — path; required
- `season` — required

**Returns**
- `people` — All-Star final-vote candidates

### people

Returns player profiles for one or more person IDs.

`GET https://statsapi.mlb.com/api/v1/people?personIds={personIds}&hydrate={hydrate}`

**Params**
- `personIds` — required; comma-separated person IDs
- `hydrate` — embed extras (e.g. stats, currentTeam)

**Returns**
- `people` — player profiles

### people_search

Searches players by full or partial name.

`GET https://statsapi.mlb.com/api/v1/people/search?names={names}`

**Params**
- `names` — required; full or partial name

**Returns**
- `people` — matching players

### people_changes

Lists players updated since a given timestamp.

`GET https://statsapi.mlb.com/api/v1/people/changes?updatedSince={updatedSince}`

**Params**
- `updatedSince` — ISO date/timestamp filter

**Returns**
- `people` — players updated since the timestamp

### people_freeAgents

Lists free agents for a season and optional league.

`GET https://statsapi.mlb.com/api/v1/people/freeAgents?season={season}&leagueId={leagueId}&hydrate={hydrate}`

**Params**
- `season` — year (typically required for results)
- `leagueId` — league filter
- `order`, `hydrate` — sort / embed

**Returns**
- `freeAgents`, `season`

### person

Returns a single player's profile.

`GET https://statsapi.mlb.com/api/v1/people/{personId}?hydrate={hydrate}`

**Params**
- `personId` — path; required
- `hydrate` — embed extras

**Returns**
- `people` — one player (`id`, `fullName`, `primaryPosition`, `currentTeam`, `batSide`, `pitchHand`, etc.)

### person_stats

Returns a player's season, career, year-by-year, or game-log stats.

`GET https://statsapi.mlb.com/api/v1/people/{personId}/stats?stats={stats}&group={group}&season={season}`

**Params**
- `personId` — path; required
- `stats` — required; e.g. `season`, `career`, `yearByYear`, `gameLog`
- `group` — required for most calls; `hitting`, `pitching`, `fielding`
- `season` — year (needed for season/gameLog)

**Returns**
- `stats` — splits and counting/rate stats

### person_stats_game

Returns a player's stats for a specific or current game.

`GET https://statsapi.mlb.com/api/v1/people/{personId}/stats/game/{gamePk}`

**Params**
- `personId` — path; required
- `gamePk` — path; game ID, or `current` for live game

**Returns**
- `stats` — that player's stats for the game

### jobs

Returns job assignments for a job type and optional date.

`GET https://statsapi.mlb.com/api/v1/jobs?jobType={jobType}&sportId={sportId}&date={date}`

**Params**
- `jobType` — required; e.g. `UMP`
- `sportId`, `date` — filters

**Returns**
- Job assignment data for the type/date

### jobs_umpires

Lists umpire assignments for a sport and date.

`GET https://statsapi.mlb.com/api/v1/jobs/umpires?sportId={sportId}&date={date}`

**Params**
- `sportId`, `date` — filters

**Returns**
- `roster` — umpire assignments

### jobs_umpire_games

Lists games worked by a given umpire in a season.

`GET https://statsapi.mlb.com/api/v1/jobs/umpires/games/{umpireId}?season={season}`

**Params**
- `umpireId` — path; required
- `season` — required

**Returns**
- Games worked by that umpire (may require auth)

### jobs_datacasters

Lists datacaster assignments for a sport and date.

`GET https://statsapi.mlb.com/api/v1/jobs/datacasters?sportId={sportId}&date={date}`

**Params**
- `sportId`, `date` — filters

**Returns**
- `roster` — datacaster assignments

### jobs_officialScorers

Lists official scorers.

`GET https://statsapi.mlb.com/api/v1/jobs/officialScorers?timecode={timecode}`

**Params**
- `timecode` — optional snapshot

**Returns**
- `roster` — official scorers

### schedule

Games for a date, range, team, or other filters.

`GET https://statsapi.mlb.com/api/v1/schedule?sportId={sportId}&date={date}&startDate={startDate}&endDate={endDate}&teamId={teamId}&leagueId={leagueId}&season={season}&gamePk={gamePk}&gamePks={gamePks}&venueIds={venueIds}&gameTypes={gameTypes}&opponentId={opponentId}&hydrate={hydrate}`

**Params**
- `sportId` / `gamePk` / `gamePks` — one required for a useful query
- `date` or `startDate`+`endDate` — day or range
- `teamId`, `leagueId`, `season`, `venueIds`, `gameTypes`, `opponentId` — filters
- `hydrate` — e.g. `team,linescore,probablePitcher`

**Returns**
- `dates` — games grouped by date (`gamePk`, status, teams, venue)
- `totalGames`, `totalItems`, `totalEvents`, `totalGamesInProgress`

### schedule_tied

Returns tied games for a season in schedule shape.

`GET https://statsapi.mlb.com/api/v1/schedule/games/tied?season={season}&gameTypes={gameTypes}&hydrate={hydrate}`

**Params**
- `season` — required
- `gameTypes`, `hydrate` — optional

**Returns**
- Same schedule shape for tied games

### schedule_postseason

Returns the postseason schedule for a season.

`GET https://statsapi.mlb.com/api/v1/schedule/postseason?season={season}&sportId={sportId}&teamId={teamId}&gameTypes={gameTypes}&seriesNumber={seriesNumber}&hydrate={hydrate}`

**Params**
- `season`, `sportId`, `teamId`, `gameTypes`, `seriesNumber`, `hydrate` — filters

**Returns**
- Postseason schedule (`dates`, totals)

### schedule_postseason_series

Returns series-level postseason structure.

`GET https://statsapi.mlb.com/api/v1/schedule/postseason/series?season={season}&sportId={sportId}&teamId={teamId}&gameTypes={gameTypes}&seriesNumber={seriesNumber}`

**Params**
- Same filters as postseason schedule (no hydrate)

**Returns**
- `series` — series-level postseason structure

### schedule_postseason_tuneIn

Returns postseason tune-in schedule data (often sparse).

`GET https://statsapi.mlb.com/api/v1/schedule/postseason/tuneIn?season={season}&sportId={sportId}&teamId={teamId}&hydrate={hydrate}`

**Params**
- `season`, `sportId`, `teamId`, `hydrate` — filters

**Returns**
- Schedule-shaped payload (often empty / little data)

### seasons

Lists season dates and metadata, or full history via `/all`.

`GET https://statsapi.mlb.com/api/v1/seasons?sportId={sportId}&divisionId={divisionId}&leagueId={leagueId}&season={season}`

`GET https://statsapi.mlb.com/api/v1/seasons/all?sportId={sportId}&divisionId={divisionId}&leagueId={leagueId}`

**Params**
- `sportId` / `divisionId` / `leagueId` — one required
- `all` — path segment for full history
- `season` — single year filter

**Returns**
- `seasons` — season dates and metadata

### season

Returns details for a single season.

`GET https://statsapi.mlb.com/api/v1/seasons/{seasonId}?sportId={sportId}`

**Params**
- `seasonId` — path; year; required
- `sportId` — required

**Returns**
- `seasons` — one season's details

### sports

Lists sports in the Stats API directory (MLB = 1).

`GET https://statsapi.mlb.com/api/v1/sports?sportId={sportId}`

**Params**
- `sportId` — optional single sport

**Returns**
- `sports` — sport directory (MLB = 1)

### sports_players

Lists all players for a sport and season.

`GET https://statsapi.mlb.com/api/v1/sports/{sportId}/players?season={season}&gameType={gameType}`

**Params**
- `sportId` — path; required
- `season` — required
- `gameType` — optional

**Returns**
- `people` — all players in that sport/season

### standings

Returns division standings with W/L, GB, ranks, and streak.

`GET https://statsapi.mlb.com/api/v1/standings?leagueId={leagueId}&season={season}&standingsTypes={standingsTypes}&date={date}&hydrate={hydrate}`

**Params**
- `leagueId` — required; e.g. `103,104`
- `season` — year
- `standingsTypes` — e.g. `regularSeason`, `springTraining`, `wildCard`
- `date` — standings as of date
- `hydrate` — embed team/league/division

**Returns**
- `records` — division groups with `teamRecords` (W/L, GB, ranks, streak)

### stats

Returns aggregated player or team stat rows with filters and sorting.

`GET https://statsapi.mlb.com/api/v1/stats?stats={stats}&group={group}&season={season}&sportIds={sportIds}&teamId={teamId}&leagueId={leagueId}&personId={personId}&playerPool={playerPool}&position={position}&gameType={gameType}&sortStat={sortStat}&order={order}&limit={limit}&offset={offset}&startDate={startDate}&endDate={endDate}&hydrate={hydrate}`

**Params**
- `stats` + `group` — required (e.g. `season` + `hitting`)
- `season`, `sportIds`, `teamId`, `leagueId`, `personId` — filters
- `playerPool`, `position`, `gameType` — more filters
- `sortStat`, `order`, `limit`, `offset` — sorting/paging (default limit 50)
- `startDate`, `endDate`, `hydrate` — range / embed

**Returns**
- `stats` — aggregated player/team stat rows

### stats_leaders

Ranked league leaders for a given stat category.

`GET https://statsapi.mlb.com/api/v1/stats/leaders?leaderCategories={leaderCategories}&season={season}&sportId={sportId}&statGroup={statGroup}&statType={statType}&leagueId={leagueId}&playerPool={playerPool}&leaderGameTypes={leaderGameTypes}&limit={limit}&hydrate={hydrate}`

**Params**
- `leaderCategories` — required; e.g. `homeRuns`, `era`, `battingAverage`
- `season`, `sportId`, `statGroup`, `leagueId` — filters
- `statType` — use `statsSingleSeason` for all-time-style queries without season
- `playerPool`, `leaderGameTypes`, `limit`, `hydrate` — optional

**Returns**
- `leagueLeaders` — ranked leaders (`rank`, `value`, `person`, `team`)

### stats_streaks

Returns active or notable streak leaders for a streak type/span.

`GET https://statsapi.mlb.com/api/v1/stats/streaks?streakType={streakType}&streakSpan={streakSpan}&season={season}&sportId={sportId}&limit={limit}&gameType={gameType}&hydrate={hydrate}`

**Params**
- `streakType` — required; e.g. `hittingStreakOverall`, `hittingStreakHome`, `onBaseAway`
- `streakSpan` — required; e.g. `career`, `season`, `currentStreak`, `notable`
- `season`, `sportId`, `limit` — required together for most queries
- `gameType`, `hydrate` — optional

**Returns**
- Active/notable streak leaderboard (availability varies)

### teams

Lists clubs with name, venue, league, and division metadata.

`GET https://statsapi.mlb.com/api/v1/teams?sportId={sportId}&season={season}&leagueIds={leagueIds}&sportIds={sportIds}&activeStatus={activeStatus}&gameType={gameType}&hydrate={hydrate}`

**Params**
- `sportId` — usually `1` for MLB
- `season`, `leagueIds`, `sportIds`, `activeStatus`, `gameType`, `hydrate` — filters

**Returns**
- `teams` — club directory (`id`, `name`, `abbreviation`, `venue`, `league`, `division`)

### teams_history

Returns historical franchise records for given team IDs.

`GET https://statsapi.mlb.com/api/v1/teams/history?teamIds={teamIds}&startSeason={startSeason}&endSeason={endSeason}`

**Params**
- `teamIds` — required
- `startSeason`, `endSeason` — year range

**Returns**
- `teams` — historical franchise records

### teams_stats

Returns season stats across all teams.

`GET https://statsapi.mlb.com/api/v1/teams/stats?season={season}&group={group}&stats={stats}&sportIds={sportIds}&gameType={gameType}&order={order}&sortStat={sortStat}&startDate={startDate}&endDate={endDate}`

**Params**
- `season` + `group` + `stats` — required
- `sportIds`, `gameType`, `order`, `sortStat`, `startDate`, `endDate` — filters

**Returns**
- `stats` — all-team season stats

### teams_affiliates

Returns an MLB club and its MiLB affiliates.

`GET https://statsapi.mlb.com/api/v1/teams/affiliates?teamIds={teamIds}&sportId={sportId}&season={season}&hydrate={hydrate}`

**Params**
- `teamIds` — required
- `sportId`, `season`, `hydrate` — optional

**Returns**
- `teams` — MLB club plus MiLB affiliates

### team

Returns a single team object.

`GET https://statsapi.mlb.com/api/v1/teams/{teamId}?season={season}&sportId={sportId}&hydrate={hydrate}`

**Params**
- `teamId` — path; required
- `season`, `sportId`, `hydrate` — optional

**Returns**
- `teams` — one team object

### team_alumni

Lists alumni for a team, season, and stat group.

`GET https://statsapi.mlb.com/api/v1/teams/{teamId}/alumni?season={season}&group={group}&hydrate={hydrate}`

**Params**
- `teamId` — path; required
- `season` + `group` — required
- `hydrate` — optional

**Returns**
- `people` — alumni for that season/group

### team_coaches

Returns a team's coaching staff.

`GET https://statsapi.mlb.com/api/v1/teams/{teamId}/coaches?season={season}&date={date}`

**Params**
- `teamId` — path; required
- `season`, `date` — optional

**Returns**
- `roster`, `rosterType`, `teamId` — coaching staff

### team_personnel

Returns front-office / personnel listing for a team.

`GET https://statsapi.mlb.com/api/v1/teams/{teamId}/personnel?date={date}`

**Params**
- `teamId` — path; required
- `date` — optional

**Returns**
- Front-office / personnel listing (often sparse)

### team_leaders

Returns team-internal statistical leaders.

`GET https://statsapi.mlb.com/api/v1/teams/{teamId}/leaders?leaderCategories={leaderCategories}&season={season}&leaderGameTypes={leaderGameTypes}&limit={limit}&hydrate={hydrate}`

**Params**
- `teamId` — path; required
- `leaderCategories` + `season` — required
- `leaderGameTypes`, `limit`, `hydrate` — optional

**Returns**
- `teamLeaders` — team-internal leaderboard

### team_roster

Returns a team's roster by type (active, 40-man, etc.).

`GET https://statsapi.mlb.com/api/v1/teams/{teamId}/roster?rosterType={rosterType}&season={season}&date={date}&hydrate={hydrate}`

**Params**
- `teamId` — path; required
- `rosterType` — e.g. `active`, `fullSeason`, `40Man`
- `season`, `date`, `hydrate` — optional

**Returns**
- `roster` — players with position/status
- `rosterType`, `teamId`

### team_stats

Returns a team's hitting, pitching, or fielding stats.

`GET https://statsapi.mlb.com/api/v1/teams/{teamId}/stats?season={season}&group={group}&stats={stats}&gameType={gameType}&sportIds={sportIds}&sitCodes={sitCodes}`

**Params**
- `teamId` — path; required
- `season` + `group` — required
- `stats` — e.g. `season`, `statSplits` (default often season)
- `gameType`, `sportIds` — filters
- `sitCodes` — situational splits (use with `stats=statSplits`)

**Returns**
- `stats` — team hitting/pitching/fielding

### team_uniforms

Returns the uniform catalog for one or more teams.

`GET https://statsapi.mlb.com/api/v1/uniforms/team?teamIds={teamIds}&season={season}`

**Params**
- `teamIds` — required
- `season` — optional

**Returns**
- `uniforms` — uniform catalog for the team(s)

### transactions

Lists transactions for a team, player, date, or date range.

`GET https://statsapi.mlb.com/api/v1/transactions?teamId={teamId}&playerId={playerId}&date={date}&startDate={startDate}&endDate={endDate}&sportId={sportId}`

**Params**
- One of: `teamId`, `playerId`, `date`, or `startDate`+`endDate` — required
- `sportId` — sport filter

**Returns**
- `transactions` — moves (`person`, `fromTeam`, `toTeam`, `typeDesc`, `description`, dates)

### venues

Lists ballparks, optionally filtered by ID or sport.

`GET https://statsapi.mlb.com/api/v1/venues?sportId={sportId}&venueIds={venueIds}&season={season}&hydrate={hydrate}`

**Params**
- `sportId` — usually `1`
- `venueIds` — comma-separated IDs
- `season`, `hydrate` — optional (`location`, `fieldInfo`)

**Returns**
- `venues` — ballpark list

### venue

Returns a single venue with location and optional field info.

`GET https://statsapi.mlb.com/api/v1/venues/{venueId}?season={season}&hydrate={hydrate}`

**Params**
- `venueId` — path; required
- `season` — optional
- `hydrate` — e.g. `fieldInfo` for dimensions

**Returns**
- `venues` — one venue (`name`, `location`, `fieldInfo`: capacity, turf, roof, distances)

### meta

Lookup tables of allowed enum values used by other endpoints.

`GET https://statsapi.mlb.com/api/v1/{type}`

**Params**
- `type` — path; required. Common values:
  - `awards`, `baseballStats`, `eventTypes`, `gameStatus`, `gameTypes`
  - `hitTrajectories`, `jobTypes`, `languages`, `leagueLeaderTypes`
  - `logicalEvents`, `metrics`, `pitchCodes`, `pitchTypes`, `platforms`
  - `positions`, `reviewReasons`, `rosterTypes`, `scheduleEventTypes`
  - `situationCodes`, `sky`, `standingsTypes`, `statGroups`, `statTypes`
  - `windDirection`

**Returns**
- Usually a raw JSON array of allowed values for other endpoints (no `copyright` wrapper)
