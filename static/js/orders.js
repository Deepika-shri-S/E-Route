
// =====================================
// E-ROUTE MANAGE ORDERS JAVASCRIPT
// =====================================


// 1. SEARCH ORDERS

const searchInput = document.getElementById("searchOrders");
const ordersTable = document.getElementById("ordersTable");

if (searchInput && ordersTable) {

    searchInput.addEventListener("input", function () {

        const searchText = this.value.toLowerCase();

        const rows = ordersTable.querySelectorAll("tbody tr");

        rows.forEach(function (row) {

            const rowText = row.textContent.toLowerCase();

            row.style.display = rowText.includes(searchText)
                ? ""
                : "none";

        });

    });

}


// 2. ASSIGN ORDER TO AGENT

const assignForm = document.getElementById("assignOrderForm");

if (assignForm) {

    assignForm.addEventListener("submit", async function (event) {

        event.preventDefault();

        const orderId = document.getElementById("order_id").value;
        const agentId = document.getElementById("agent_id").value;

        const message = document.getElementById("assignMessage");
        const submitButton = assignForm.querySelector("button[type='submit']");

        message.textContent = "";
        message.className = "message";

        if (!orderId || !agentId) {

            message.textContent = "Please select both an order and an agent.";
            message.classList.add("error");

            return;

        }

        submitButton.disabled = true;
        submitButton.textContent = "Assigning...";

        try {

            const response = await fetch("/api/admin/assign-order", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    order_id: orderId,
                    agent_id: agentId
                })

            });

            const result = await response.json();

            if (!response.ok || !result.success) {

                message.textContent = result.message || "Unable to assign order.";
                message.classList.add("error");

                submitButton.disabled = false;
                submitButton.textContent = "Assign Order";

                return;

            }

            message.textContent = result.message;
            message.classList.add("success");

            // Refresh the page to show the updated assignment.
            setTimeout(function () {
                window.location.reload();
            }, 1000);

        }

        catch (error) {

            message.textContent = "Unable to connect to the server.";
            message.classList.add("error");

            submitButton.disabled = false;
            submitButton.textContent = "Assign Order";

        }

    });

}
