import { patch } from "@web/core/utils/patch";

import { ExpenseKanbanController } from "@hr_expense/views/kanban";
import { ExpenseListController } from "@hr_expense/views/list";

// Only who approves expenses sends them: hide "Submit" from the list and kanban.
for (const controller of [ExpenseListController, ExpenseKanbanController]) {
    patch(controller.prototype, {
        _displayAction(action) {
            if (action === "action_submit" && !this.userIsExpenseTeamApprover) {
                return false;
            }
            return super._displayAction(action);
        },
    });
}
