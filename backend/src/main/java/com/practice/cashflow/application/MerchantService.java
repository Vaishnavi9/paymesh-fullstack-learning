package com.practice.cashflow.application;


import com.practice.cashflow.adapter.out.persistence.Merchant;
import com.practice.cashflow.adapter.out.persistence.MerchantRepository;
import com.practice.cashflow.adapter.out.persistence.MerchantStatus;
import org.springframework.data.domain.KeysetScrollPosition;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Window;
import org.springframework.stereotype.Service;

import java.util.Optional;
import java.util.UUID;

@Service
public class MerchantService {


    private final MerchantRepository merchantRepository;

    public MerchantService(MerchantRepository merchantRepository) {
        this.merchantRepository = merchantRepository;
    }

    public Optional<Merchant> findById(UUID merchantId) {
        return merchantRepository.findById(merchantId);
    }

    public Page<Merchant> findByStatus (
            MerchantStatus status,
            String name,
            Pageable pageable
    ) {
        if(name != null) {
            if(name.isBlank()) {
                throw new InvalidMerchantFilterException(
                        "name must contain at least one non-whitespace character");
            }

            if(name.length() > 80) {
                throw new InvalidMerchantFilterException("name must not exceed 80 characters");
            }

            name = name.strip();
        }
        return merchantRepository.findMerchants(status, name, pageable);
    }

    public Window<Merchant> scrollByStatus (
            MerchantStatus merchantStatus,
            KeysetScrollPosition position
    ) {
        return merchantRepository
                .findFirst50ByStatusOrderByDisplayNameAscMerchantIdAsc(
                        merchantStatus, position);
    }
}
