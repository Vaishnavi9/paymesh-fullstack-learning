package com.practice.cashflow.adapter.out.persistence;

import org.springframework.data.domain.KeysetScrollPosition;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Window;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.util.Optional;
import java.util.UUID;

public interface MerchantRepository extends JpaRepository<Merchant, UUID> {
    Page<Merchant> findByStatus(MerchantStatus status, Pageable pageable);

    @Query("""
    SELECT m FROM Merchant m WHERE
        (:status IS NULL OR m.status = :status)
            AND (
                CAST(:name AS String) IS NULL
                OR LOCATE(
                    LOWER(CAST(:name AS String)), LOWER(m.displayName)) > 0
                )
    """)
    Page<Merchant> findMerchants(
            @Param("status") MerchantStatus status,
            @Param("name") String name,
            Pageable pageable);

    Window<Merchant> findFirst50ByStatusOrderByDisplayNameAscMerchantIdAsc(
            MerchantStatus status,
            KeysetScrollPosition position
    );
}
