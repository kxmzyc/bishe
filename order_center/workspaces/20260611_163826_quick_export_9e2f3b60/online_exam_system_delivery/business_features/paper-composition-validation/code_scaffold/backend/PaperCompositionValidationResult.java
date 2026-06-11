package com.bishefactory.generated.backend.business;

import java.util.ArrayList;
import java.util.List;

/**
 * Result skeleton for Paper composition validation for duplicate questions, question type quota, total score, and subject consistency..
 */
public class PaperCompositionValidationResult {

    private boolean accepted;
    private String message;
    private List<String> validationMessages = new ArrayList<>();

    public boolean isAccepted() {
        return accepted;
    }

    public void setAccepted(boolean accepted) {
        this.accepted = accepted;
    }

    public String getMessage() {
        return message;
    }

    public void setMessage(String message) {
        this.message = message;
    }

    public List<String> getValidationMessages() {
        return validationMessages;
    }

    public void setValidationMessages(List<String> validationMessages) {
        this.validationMessages = validationMessages;
    }
}
