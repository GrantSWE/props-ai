document.addEventListener("DOMContentLoaded", () => {
    // For right-grid color on selection
    const teamLinks = document.querySelectorAll(".right-grid a");

    teamLinks.forEach((link) => {
        link.addEventListener("click", (event) => {
            event.preventDefault(); // Prevent default link behavior

            // Remove the 'selected' class from all links
            teamLinks.forEach((link) => link.classList.remove("selected"));

            // Add the 'selected' class to the clicked link
            link.classList.add("selected");
        });
    });

    // Team abbreviation to full name mapping
    const teamMap = {
        ATL: "Atlanta Hawks",
        BOS: "Boston Celtics",
        BKN: "Brooklyn Nets",
        CHA: "Charlotte Hornets",
        CHI: "Chicago Bulls",
        CLE: "Cleveland Cavaliers",
        DAL: "Dallas Mavericks",
        DEN: "Denver Nuggets",
        DET: "Detroit Pistons",
        GSW: "Golden State Warriors",
        HOU: "Houston Rockets",
        IND: "Indiana Pacers",
        LAC: "Los Angeles Clippers",
        LAL: "Los Angeles Lakers",
        MEM: "Memphis Grizzlies",
        MIA: "Miami Heat",
        MIL: "Milwaukee Bucks",
        MIN: "Minnesota Timberwolves",
        NOP: "New Orleans Pelicans",
        NYK: "New York Knicks",
        OKC: "Oklahoma City Thunder",
        ORL: "Orlando Magic",
        PHI: "Philadelphia 76ers",
        PHX: "Phoenix Suns",
        POR: "Portland Trail Blazers",
        SAC: "Sacramento Kings",
        SAS: "San Antonio Spurs",
        TOR: "Toronto Raptors",
        UTA: "Utah Jazz",
        WAS: "Washington Wizards",
    };

    // Variables for game links, table captions, and table bodies
    const gameLinks = document.querySelectorAll(".right-grid a");
    const team1Caption = document.querySelector(".table-team-1 caption");
    const team2Caption = document.querySelector(".table-team-2 caption");
    const team1TableBody = document.querySelector(".table-team-1 tbody");
    const team2TableBody = document.querySelector(".table-team-2 tbody");

    // Add click event listeners to game links
    gameLinks.forEach((gameLink) => {
        gameLink.addEventListener("click", (event) => {
            event.preventDefault(); // Prevent default link behavior

            // Extract game details from the link text
            const gameDetails = gameLink.textContent.split("@");
            const awayTeamAbbr = gameDetails[0].trim();
            const homeTeamAbbr = gameDetails[1].split("\n")[0].trim();

            // Get full team names
            const homeTeamFull = teamMap[homeTeamAbbr] || homeTeamAbbr;
            const awayTeamFull = teamMap[awayTeamAbbr] || awayTeamAbbr;

            // Update table captions
            team1Caption.textContent = `${homeTeamFull} Predicted Stats`;
            team2Caption.textContent = `${awayTeamFull} Predicted Stats`;

            // Fetch predicted stats for the selected game
            const gameId = gameLink.dataset.gameId; // Assume each link has a data-game-id attribute

            console.log("Fetching team data for:", gameId);
            
            fetch(`/fetch-team-data/${gameId}`)
                .then((response) => response.json())
                .then((data) => {
                    if (data.error) {
                        console.error("Error fetching data:", data.error);
                        return;
                    }

                    // Populate home team stats table
                    team1TableBody.innerHTML = "";
                    data.home_team.forEach((player) => {
                        const row = `<tr>
                            <td>${player.name}</td>
                            <td>${player.points}</td>
                            <td>${player.rebounds}</td>
                            <td>${player.assists}</td>
                            <td>${player.blocks}</td>
                            <td>${player.steals}</td>
                            <td>${player.fg3a}</td>
                            <td>${player.fg3m}</td>
                        </tr>`;
                        team1TableBody.insertAdjacentHTML("beforeend", row);
                    });

                    // Populate away team stats table
                    team2TableBody.innerHTML = "";
                    data.away_team.forEach((player) => {
                        const row = `<tr>
                            <td>${player.name}</td>
                            <td>${player.points}</td>
                            <td>${player.rebounds}</td>
                            <td>${player.assists}</td>
                            <td>${player.blocks}</td>
                            <td>${player.steals}</td>
                            <td>${player.fg3a}</td>
                            <td>${player.fg3m}</td>
                        </tr>`;
                        team2TableBody.insertAdjacentHTML("beforeend", row);
                    });
                })
                .catch((error) => {
                    console.error("Error fetching predicted stats:", error);
                });
        });
    });
});
