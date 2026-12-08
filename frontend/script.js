
const form = document.getElementById("waterForm");
const result = document.getElementById("result");
const predictBtn = document.getElementById("predictBtn");

const fields = [
    "ph",
    "Hardness",
    "Solids",
    "Chloramines",
    "Sulfate",
    "Conductivity",
    "Organic_carbon",
    "Trihalomethanes",
    "Turbidity"
];

// Load sample water values
document.getElementById("sampleBtn")
    .addEventListener("click", function () {

        const sample = [
            7.2, 190, 20000, 7, 330,
            420, 14, 65, 4
        ];

        fields.forEach((field, index) => {
            document.getElementById(field).value = sample[index];
        });

        result.hidden = true;
    });

// Reset previous result
form.addEventListener("reset", function () {
    result.hidden = true;
});

// Submit water parameters
form.addEventListener("submit", async function (event) {

    event.preventDefault();

    const data = {};

    fields.forEach(field => {
        data[field] = Number(
            document.getElementById(field).value
        );
    });

    const model = document.getElementById("model").value;

    predictBtn.disabled = true;
    predictBtn.textContent = "Analyzing...";
    result.hidden = true;

    try {

        const response = await fetch(
            `/predict?model_name=${encodeURIComponent(model)}`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(data)
            }
        );

        if (!response.ok) {
            throw new Error("Prediction request failed.");
        }

        const output = await response.json();

        const predictionText =
            document.getElementById("predictionText");

        const resultIcon =
            document.getElementById("resultIcon");

        if (output.prediction === 1) {

            predictionText.textContent = "Predicted Potable";
            predictionText.className = "potable";
            resultIcon.textContent = "💧";

        } else {

            predictionText.textContent = "Predicted Non-Potable";
            predictionText.className = "non-potable";
            resultIcon.textContent = "⚠️";

        }

        const modelName =
            document.getElementById("model").selectedOptions[0].text;

        document.getElementById("modelText").textContent =
            "Prediction using " + modelName;

        result.hidden = false;

        result.scrollIntoView({
            behavior: "smooth"
        });

    } catch (error) {

        alert("Unable to predict. Check your FastAPI server.");
        console.error(error);

    } finally {

        predictBtn.disabled = false;
        predictBtn.textContent = "Analyze Water";

    }

});
