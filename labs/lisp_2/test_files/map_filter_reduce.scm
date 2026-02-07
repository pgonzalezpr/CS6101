(begin
  (define (map function link)
    (if (equal? (length link) 0)
      (list)
      (append (list (function (car link))) (map function (cdr link)))
      )
    )

  (define (filter function link)
    (if (equal? (length link) 0)
      (list)
      (if (equal? (function (car link)) #t)
        (append (list (car link)) (filter function (cdr link)))
        (filter function (cdr link)))
      )
  )

  (define (reduce function link val)
    (if (equal? (length link) 0)
      val
      (reduce function (cdr link) (function val (car link)))
      )
  )
)