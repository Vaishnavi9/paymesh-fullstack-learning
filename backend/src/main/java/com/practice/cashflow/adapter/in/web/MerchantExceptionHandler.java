package com.practice.cashflow.adapter.in.web;


import com.practice.cashflow.application.InvalidMerchantFilterException;
import org.springframework.http.HttpStatus;
import org.springframework.http.ProblemDetail;
import org.springframework.messaging.handler.annotation.support.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Objects;

@RestControllerAdvice(assignableTypes = MerchantController.class)
public class MerchantExceptionHandler {

    @ExceptionHandler(MethodArgumentTypeMismatchException.class)
    public ProblemDetail handleInvalidParameter(
            MethodArgumentTypeMismatchException exception
    ) {
        ProblemDetail problemDetail = ProblemDetail
                .forStatusAndDetail(HttpStatus.BAD_REQUEST,
                        "Invalid value for parameter '" + exception.getName()+ ".");

        problemDetail.setDetail("Invalid request parameter");
        problemDetail.setProperty("code", "INVALID_PARAMETER");

        return problemDetail;
    }


    @ExceptionHandler(InvalidMerchantFilterException.class)
    public ProblemDetail handleInvalidFilter(InvalidMerchantFilterException exception) {
        return invalidParameter(exception.getMessage());
    }

    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ProblemDetail handleInvalidSearch(
            MethodArgumentNotValidException exception
    ) {
        ProblemDetail problemDetail = invalidParameter("One or more search parameters are invalid");

        Map<String, String> errors = new LinkedHashMap<>();

        // assert exception.getBindingResult() != null;
        for (var error: Objects
                .requireNonNull(exception.getBindingResult())
                .getFieldErrors()) {
            String field = error.getField();

            if("nameValid".equals(field)) {
                field = "name";
            }

            String message = error.isBindingFailure()
                    ? "Invalid value for this parameter."
                             : error.getDefaultMessage();

            errors.putIfAbsent(field, message == null ? "Invalid value." : message);
        }

        problemDetail.setProperty("errors", errors);
        return problemDetail;
    }



    private ProblemDetail invalidParameter(String detail) {
        ProblemDetail problemDetail = ProblemDetail.forStatusAndDetail(
                HttpStatus.BAD_REQUEST,
                detail
        );

        problemDetail.setTitle("Invalid request parameter");
        problemDetail.setProperty("code", "INVALID_PARAMETER");

        return problemDetail;
    }

}
