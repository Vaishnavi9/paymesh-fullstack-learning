package com.practice.cashflow.adapter.in.web;


import com.practice.cashflow.adapter.out.persistence.MerchantStatus;
import com.practice.cashflow.application.InvalidMerchantFilterException;
import com.practice.cashflow.application.MerchantService;
import jakarta.validation.Valid;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.ScrollPosition;
import org.springframework.data.web.PageableDefault;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.Map;
import java.util.UUID;

@RestController
@RequestMapping("v1/merchants")
public class MerchantController {

    private final MerchantService merchantService;


    public MerchantController(MerchantService merchantService) {
        this.merchantService = merchantService;
    }


    @GetMapping("/{merchantId}")
    public ResponseEntity<MerchantResponse> getMerchant(
            @PathVariable("merchantId") UUID merchantId) {
        return merchantService
                .findById(merchantId)
                .map(
                        merchant -> new MerchantResponse(
                                merchant.getMerchantId(),
                                merchant.getMerchantCode(),
                                merchant.getDisplayName(),
                                merchant.getStatus().name(),
                                merchant.getCreatedAt()
                        )
                )
                .map(ResponseEntity::ok)
                .orElseGet(() -> ResponseEntity.notFound().build());
    }


    @GetMapping
    public ResponseEntity<Page<MerchantResponse>> getMerchant(
            @RequestParam(value = "status", required = false) MerchantStatus status,
            @RequestParam(value="name", required = false) String name,
            @PageableDefault(
                    size = 20,
                    sort = {"displayName","merchantId"}
            ) Pageable pageable
    ) {
        Page<MerchantResponse> responsePage = merchantService
                .findByStatus(status, name, pageable)
                .map(merchant -> new MerchantResponse(
                        merchant.getMerchantId(),
                        merchant.getMerchantCode(),
                        merchant.getDisplayName(),
                        merchant.getStatus().name(),
                        merchant.getCreatedAt()
                ));
        return ResponseEntity.ok(responsePage);
    }


    @GetMapping("/search")
    public ResponseEntity<Page<MerchantResponse>> searchMerchants (
            @Valid @ModelAttribute MerchantSearchRequest request,
            @PageableDefault(
                    size=20,
                    sort = {"displayName", "merchantId"}
            ) Pageable pageable){

        Page<MerchantResponse> responsePage = merchantService
                .findByStatus(request.status(), request.name(), pageable)
                .map(merchant -> new MerchantResponse(
                        merchant.getMerchantId(),
                        merchant.getMerchantCode(),
                        merchant.getDisplayName(),
                        merchant.getStatus().name(),
                        merchant.getCreatedAt()
                ));

        return ResponseEntity.ok(responsePage);
        }


        @GetMapping("/scroll")
        public ResponseEntity<MerchantWindowResponse> scrollMerchants(
                @RequestParam("status") MerchantStatus status,
                @RequestParam(value = "afterName", required = false) String afterName,
                @RequestParam(value = "afterId", required=false) UUID afterId
        ) {

        if ((afterName == null) != (afterId == null)) {
            throw new InvalidMerchantFilterException(
                    "afterName and afterId must be supplied together"
            );
        }

        var position = afterId == null ?
                       ScrollPosition.keyset()
                       : ScrollPosition.forward(
                               Map.of("displayName", afterName,
                                       "merchantId", afterId)
                       );
            var window = merchantService.scrollByStatus(status, position);
            var items = window.map(
                    merchant -> new MerchantResponse(
                           merchant.getMerchantId(),
                           merchant.getMerchantCode(),
                            merchant.getDisplayName(),
                            merchant.getStatus().name(),
                            merchant.getCreatedAt()
                    )
            ).getContent();

            MerchantWindowResponse.Cursor nextCursor = null;

            if (window.hasNext() && !window.isEmpty()) {
                var last = window.getContent().getLast();

                nextCursor = new MerchantWindowResponse.Cursor(
                        last.getDisplayName(),
                        last.getMerchantId()
                );
            }

            return ResponseEntity.ok(
                    new MerchantWindowResponse(
                            items, window.hasNext(), nextCursor
                    )
            );
        }

    }


