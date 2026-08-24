// ============================================================
// CODEPILOT AI - FRONTEND
// ============================================================

// FastAPI serves frontend and backend on same origin
const API_URL = "";

let repositoryId = null;


// ============================================================
// DOM READY
// ============================================================

document.addEventListener("DOMContentLoaded", () => {

    console.log("🚀 CODEPILOT AI LOADED");


    // ========================================================
    // GET ELEMENTS
    // ========================================================

    const analyzeButton =
        document.getElementById("analyzeButton");

    const githubInput =
        document.getElementById("githubUrl");

    const cloneStatus =
        document.getElementById("cloneStatus");

    const questionSection =
        document.getElementById("questionSection");

    const askButton =
        document.getElementById("askButton");

    const questionInput =
        document.getElementById("question");

    const answerSection =
        document.getElementById("answerSection");

    const answer =
        document.getElementById("answer");

    const sources =
        document.getElementById("sources");


    // ========================================================
    // CHECK REQUIRED ELEMENTS
    // ========================================================

    console.log("ANALYZE BUTTON:", analyzeButton);
    console.log("GITHUB INPUT:", githubInput);
    console.log("CLONE STATUS:", cloneStatus);
    console.log("QUESTION SECTION:", questionSection);
    console.log("ASK BUTTON:", askButton);
    console.log("ANSWER SECTION:", answerSection);


    if (!analyzeButton) {
        console.error("❌ analyzeButton not found");
        return;
    }

    if (!githubInput) {
        console.error("❌ githubUrl not found");
        return;
    }

    if (!cloneStatus) {
        console.error("❌ cloneStatus not found");
        return;
    }

    console.log("✅ All required frontend elements found");


    // ========================================================
    // ANALYZE REPOSITORY
    // ========================================================

    analyzeButton.addEventListener(
        "click",
        async (event) => {

            event.preventDefault();

            console.log("");
            console.log("================================");
            console.log("🔥 ANALYZE BUTTON CLICKED");
            console.log("================================");


            // ------------------------------------------------
            // GET URL
            // ------------------------------------------------

            const githubUrl =
                githubInput.value.trim();


            console.log(
                "🔗 GitHub URL:",
                githubUrl
            );


            // ------------------------------------------------
            // VALIDATE URL
            // ------------------------------------------------

            if (!githubUrl) {

                cloneStatus.textContent =
                    "❌ Please enter a GitHub repository URL.";

                cloneStatus.style.color =
                    "#dc2626";

                return;
            }


            if (!githubUrl.includes("github.com/")) {

                cloneStatus.textContent =
                    "❌ Please enter a valid GitHub repository URL.";

                cloneStatus.style.color =
                    "#dc2626";

                return;
            }


            // ------------------------------------------------
            // RESET OLD STATE
            // ------------------------------------------------

            repositoryId = null;


            if (questionSection) {
                questionSection.style.display = "none";
            }


            if (answerSection) {
                answerSection.style.display = "none";
            }


            if (answer) {
                answer.textContent = "";
            }


            if (sources) {
                sources.innerHTML = "";
            }


            // ------------------------------------------------
            // DISABLE BUTTON
            // ------------------------------------------------

            analyzeButton.disabled = true;

            analyzeButton.textContent =
                "⏳ Analyzing Repository...";


            // IMPORTANT:
            // No fake progress messages here.
            // The backend is actually processing the repository.

            cloneStatus.textContent =
                "Analyzing your repository...";

            cloneStatus.style.color =
                "#4f46e5";


            console.log(
                "➡️ POST:",
                API_URL + "/repository/clone"
            );


            try {

                // ------------------------------------------------
                // SEND REQUEST TO BACKEND
                // ------------------------------------------------

                const response =
                    await fetch(
                        API_URL + "/repository/clone",
                        {
                            method: "POST",

                            headers: {
                                "Content-Type":
                                    "application/json"
                            },

                            body: JSON.stringify({
                                github_url:
                                    githubUrl
                            })
                        }
                    );


                console.log(
                    "⬅️ Backend response:",
                    response.status
                );


                // ------------------------------------------------
                // READ RESPONSE
                // ------------------------------------------------

                const text =
                    await response.text();


                console.log(
                    "⬅️ Raw backend response:",
                    text
                );


                let data;


                try {

                    data =
                        JSON.parse(text);

                } catch (jsonError) {

                    console.error(
                        "JSON ERROR:",
                        jsonError
                    );

                    throw new Error(
                        "Backend returned invalid JSON."
                    );
                }


                console.log(
                    "📦 Backend data:",
                    data
                );


                // ------------------------------------------------
                // HANDLE BACKEND ERROR
                // ------------------------------------------------

                if (!response.ok) {

                    throw new Error(
                        data.detail ||
                        data.error ||
                        data.message ||
                        "Repository analysis failed."
                    );
                }


                // ------------------------------------------------
                // GET REPOSITORY ID
                // ------------------------------------------------

                repositoryId =
                    data.repository_id ||
                    data.repo_id ||
                    data.id;


                if (!repositoryId) {

                    throw new Error(
                        "Backend did not return a repository ID."
                    );
                }


                console.log(
                    "✅ Repository ID:",
                    repositoryId
                );


                // ------------------------------------------------
                // SUCCESS
                // ------------------------------------------------

                const chunkCount =
                    data.chunk_count || 0;


                cloneStatus.textContent =
                    `✅ Repository ready! ${chunkCount} chunks indexed.`;

                cloneStatus.style.color =
                    "#16a34a";


                // ------------------------------------------------
                // SHOW ASK CODEPILOT
                // ------------------------------------------------

                if (questionSection) {

                    questionSection.style.display =
                        "block";


                    questionSection.scrollIntoView({
                        behavior: "smooth",
                        block: "start"
                    });
                }


                // ------------------------------------------------
                // CLEAR OLD QUESTION
                // ------------------------------------------------

                if (questionInput) {
                    questionInput.value = "";
                }


                console.log(
                    "🎉 REPOSITORY ANALYSIS COMPLETE"
                );


            } catch (error) {

                console.error(
                    "❌ REPOSITORY ANALYSIS ERROR:",
                    error
                );


                cloneStatus.textContent =
                    "❌ " + error.message;


                cloneStatus.style.color =
                    "#dc2626";


                repositoryId = null;

            } finally {

                analyzeButton.disabled =
                    false;

                analyzeButton.textContent =
                    "Analyze Repository";

            }

        }
    );


    // ========================================================
    // QUESTION SUGGESTIONS
    // ========================================================

    const suggestions =
        document.querySelectorAll(
            ".suggestion"
        );


    console.log(
        "💡 Suggestions found:",
        suggestions.length
    );


    suggestions.forEach(
        (suggestion) => {

            suggestion.addEventListener(
                "click",
                () => {

                    const selectedQuestion =
                        suggestion.dataset.question;


                    console.log(
                        "💡 Selected question:",
                        selectedQuestion
                    );


                    if (!questionInput) {
                        return;
                    }


                    questionInput.value =
                        selectedQuestion;


                    questionInput.focus();


                    questionInput.setSelectionRange(
                        questionInput.value.length,
                        questionInput.value.length
                    );

                }
            );

        }
    );


    // ========================================================
    // ASK CODEPILOT
    // ========================================================

    if (askButton) {

        askButton.addEventListener(
            "click",
            async (event) => {

                event.preventDefault();


                console.log("");
                console.log("================================");
                console.log("🤖 ASK CODEPILOT");
                console.log("================================");


                // ------------------------------------------------
                // CHECK REPOSITORY
                // ------------------------------------------------

                if (!repositoryId) {

                    if (answerSection) {
                        answerSection.style.display =
                            "block";
                    }


                    if (answer) {

                        answer.textContent =
                            "❌ Please analyze a repository first.";
                    }

                    return;
                }


                // ------------------------------------------------
                // GET QUESTION
                // ------------------------------------------------

                const question =
                    questionInput.value.trim();


                if (!question) {

                    if (answerSection) {
                        answerSection.style.display =
                            "block";
                    }


                    if (answer) {

                        answer.textContent =
                            "❌ Please enter a question.";
                    }


                    questionInput.focus();

                    return;
                }


                console.log(
                    "❓ Question:",
                    question
                );


                // ------------------------------------------------
                // SHOW ANSWER SECTION
                // ------------------------------------------------

                if (answerSection) {

                    answerSection.style.display =
                        "block";
                }


                // ------------------------------------------------
                // DISABLE ASK BUTTON
                // ------------------------------------------------

                askButton.disabled = true;

                askButton.textContent =
                    "⏳ Thinking...";


                // ------------------------------------------------
                // SHOW LOADING
                // ------------------------------------------------

                if (answer) {

                    answer.textContent =
                        "🤖 CodePilot is analyzing the repository...";
                }


                if (sources) {
                    sources.innerHTML = "";
                }


                try {

                    // ------------------------------------------------
                    // SEND QUESTION
                    // ------------------------------------------------

                    console.log(
                        "➡️ POST:",
                        API_URL + "/repository/ask"
                    );


                    const response =
                        await fetch(
                            API_URL + "/repository/ask",
                            {
                                method: "POST",

                                headers: {
                                    "Content-Type":
                                        "application/json"
                                },

                                body: JSON.stringify({

                                    repository_id:
                                        repositoryId,

                                    question:
                                        question

                                })
                            }
                        );


                    console.log(
                        "⬅️ Ask response:",
                        response.status
                    );


                    // ------------------------------------------------
                    // READ RESPONSE
                    // ------------------------------------------------

                    const text =
                        await response.text();


                    console.log(
                        "⬅️ Ask raw response:",
                        text
                    );


                    let data;


                    try {

                        data =
                            JSON.parse(text);

                    } catch {

                        throw new Error(
                            "Backend returned invalid JSON."
                        );
                    }


                    console.log(
                        "📦 Ask data:",
                        data
                    );


                    // ------------------------------------------------
                    // HANDLE ERROR
                    // ------------------------------------------------

                    if (!response.ok) {

                        throw new Error(
                            data.detail ||
                            data.error ||
                            data.message ||
                            "Failed to get answer."
                        );
                    }


                    // ------------------------------------------------
                    // DISPLAY ANSWER
                    // ------------------------------------------------

                    if (answer) {

                        answer.textContent =
                            data.answer ||
                            "No answer received.";
                    }


                    // ------------------------------------------------
                    // DISPLAY SOURCES
                    // ------------------------------------------------

                    if (sources) {

                        sources.innerHTML = "";


                        if (
                            Array.isArray(data.sources) &&
                            data.sources.length > 0
                        ) {

                            data.sources.forEach(
                                (source) => {

                                    const li =
                                        document.createElement(
                                            "li"
                                        );


                                    // String source

                                    if (
                                        typeof source ===
                                        "string"
                                    ) {

                                        li.textContent =
                                            source;
                                    }


                                    // Object source

                                    else if (
                                        typeof source ===
                                            "object" &&
                                        source !== null
                                    ) {

                                        li.textContent =
                                            source.file ||
                                            source.source ||
                                            source.path ||
                                            source.filename ||
                                            JSON.stringify(
                                                source
                                            );
                                    }


                                    // Other type

                                    else {

                                        li.textContent =
                                            String(source);
                                    }


                                    sources.appendChild(li);

                                }
                            );


                        } else {

                            const li =
                                document.createElement(
                                    "li"
                                );


                            li.textContent =
                                "Repository context was used to generate this answer.";


                            sources.appendChild(li);
                        }

                    }


                    // ------------------------------------------------
                    // SCROLL TO ANSWER
                    // ------------------------------------------------

                    if (answerSection) {

                        answerSection.scrollIntoView({
                            behavior: "smooth",
                            block: "start"
                        });

                    }


                    console.log(
                        "✅ QUESTION ANSWERED SUCCESSFULLY"
                    );


                } catch (error) {

                    console.error(
                        "❌ QUESTION ERROR:",
                        error
                    );


                    if (answer) {

                        answer.textContent =
                            "❌ " + error.message;
                    }

                } finally {

                    askButton.disabled =
                        false;

                    askButton.textContent =
                        "Ask CodePilot";

                }

            }
        );

    }


    // ========================================================
    // ENTER KEY FOR GITHUB URL
    // ========================================================

    githubInput.addEventListener(
        "keydown",
        (event) => {

            if (
                event.key === "Enter" &&
                !analyzeButton.disabled
            ) {

                event.preventDefault();

                analyzeButton.click();

            }

        }
    );


    // ========================================================
    // CTRL + ENTER FOR QUESTIONS
    // ========================================================

    if (questionInput && askButton) {

        questionInput.addEventListener(
            "keydown",
            (event) => {

                if (
                    event.key === "Enter" &&
                    event.ctrlKey &&
                    !askButton.disabled
                ) {

                    event.preventDefault();

                    askButton.click();

                }

            }
        );

    }


    // ========================================================
    // FINAL LOG
    // ========================================================

    console.log(
        "✅ CodePilot event listeners ready."
    );

});